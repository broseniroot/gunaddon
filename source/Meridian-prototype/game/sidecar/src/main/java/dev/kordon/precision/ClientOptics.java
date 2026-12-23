package dev.kordon.precision;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.client.Minecraft;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Hooks only already loaded client data. No packets, raycasts, chunk loads, entity scans or extra world passes. */
@Mod.EventBusSubscriber(modid=PolarisMod.ID,value=Dist.CLIENT,bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class ClientOptics {
    private static final String ID="kordon_precision:polaris";
    private static final ScopeState STATE=new ScopeState();
    private static LocalPlayer owner;
    private static float oldYaw,oldPitch;
    private static boolean scoped, active, hasSever;
    private static KeyMapping breathKey;
    private static boolean bound;
    private static int mag=4,lastMag=-1; private static String lastStatus="",label="";
    private static void discoverBreath(){
        if(bound)return;bound=true;
        try {Object o=Class.forName("com.atsuishio.superbwarfare.init.ModKeyMappings",false,ClientOptics.class.getClassLoader()).getField("BREATH").get(null);if(o instanceof KeyMapping k)breathKey=k;}
        catch(ReflectiveOperationException|LinkageError ignored){} // standalone pack: no invented default binding
    }
    @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e){
        if(e.phase!=TickEvent.Phase.END)return;
        Minecraft mc=Minecraft.getInstance();LocalPlayer p=mc.player;
        if(p!=owner){owner=p;oldYaw=oldPitch=0;scoped=false;active=false;STATE.clear();}
        if(p==null)return;
        ItemStack held=p.getMainHandItem(); CompoundTag tag=held.getTag();
        // cheap branch before the type-specific TaCZ calls; does not create NBT on any item.
        if(tag==null || !ID.equals(tag.getString("GunId")) || mc.screen!=null || !p.isAlive() || !mc.options.getCameraType().isFirstPerson()){
            if(active){removeOffset(p);STATE.clear();active=false;scoped=false;} return;
        }
        active=true;LocalPrefs.init();discoverBreath();
        IClientPlayerGunOperator op=IClientPlayerGunOperator.fromLocalPlayer(p);
        scoped=op!=null && op.isAim() && op.getClientAimingProgress(1f)>.72f;
        if(!scoped){removeOffset(p);STATE.rest();lastMag=-1;lastStatus="";return;}
        boolean moving=p.getDeltaMovement().horizontalDistanceSqr()>.0025;
        boolean prone=op.isCrawl(),supported=LocalPrefs.support && prone && p.onGround() && !moving;
        STATE.tick(moving,prone,supported,breathKey!=null && breathKey.isDown(),LocalPrefs.sway,LocalPrefs.breathe);
        applyOffset(p, LocalPrefs.sway?STATE.yaw():0, LocalPrefs.sway?STATE.pitch():0);
        IGun gun=IGun.getIGunOrNull(held);
        hasSever=false;
        if(gun!=null){
            ResourceLocation a=gun.getAttachmentId(held,AttachmentType.SCOPE);
            hasSever=a!=null && (a.toString().equals("kordon_precision:sever24") || a.toString().equals("kordon_precision:sever24_taiga") || a.toString().equals("kordon_precision:sever24_night"));
        }
        if(hasSever)mag=Math.max(1,Math.min(32,Math.round(gun.getAimingZoom(held))));
        String s=STATE.status();if(mag!=lastMag || !s.equals(lastStatus)){
            if(hasSever && lastMag>=0 && mag!=lastMag)ClientAudio.dial(p,held);
            if(s.equals("HOLD") && !lastStatus.equals("HOLD"))ClientAudio.breath(p,held);
            lastStatus=s;lastMag=mag;label=mag+"×  "+I18n.get("hud.kordon_precision."+s.toLowerCase(java.util.Locale.ROOT));
        }
    }
    private static void applyOffset(LocalPlayer p,float y,float x){
        float dy=y-oldYaw,dx=x-oldPitch;
        if(dy!=0)p.setYRot(p.getYRot()+dy);
        if(dx!=0){float before=p.getXRot(),after=Math.max(-89.9f,Math.min(89.9f,before+dx));p.setXRot(after);x=oldPitch+after-before;}
        oldYaw=y;oldPitch=x;
    }
    private static void removeOffset(LocalPlayer p){if(oldYaw!=0 || oldPitch!=0)applyOffset(p,0f,0f);oldYaw=oldPitch=0;}
    @SubscribeEvent public static void hud(RenderGuiEvent.Post e){
        if(!scoped || !hasSever || !LocalPrefs.hud)return;
        Minecraft mc=Minecraft.getInstance();if(mc.player!=owner || mc.screen!=null || mc.options.hideGui || !mc.options.getCameraType().isFirstPerson())return;
        GuiGraphics g=e.getGuiGraphics();int w=g.guiWidth(),h=g.guiHeight();if(w<100||h<70)return;
        int cx=w/2,cy=h/2;int arm=Math.max(13,Math.min(Math.min(w,h)/7,30)),gap=LocalPrefs.dynamic?3+Math.min(6,(int)(STATE.amplitude()*22)):3;
        int ink=LocalPrefs.light?0xffefb570:0xbe727b83, mark=LocalPrefs.light?0xa6e8ddd0:0x99665c56;
        // Sparse UI geometry; reference's amber center, short notched wings, no second camera.
        g.fill(cx-arm,cy-3,cx-arm+1,cy+4,mark);g.fill(cx+arm,cy-3,cx+arm+1,cy+4,mark);
        g.fill(cx-3,cy-arm,cx+4,cy-arm+1,mark);g.fill(cx-3,cy+arm,cx+4,cy+arm+1,mark);
        // The native TaCZ scope model owns the center; never draw a second center dot or hairs.
        for(int i=1;i<=2;i++){int u=gap+i*5;if(u>=arm)break;g.fill(cx+u,cy+4,cx+u+1,cy+6,mark);g.fill(cx-u,cy+4,cx-u+1,cy+6,mark);}
        int box=Math.max(52,mc.font.width(label)+6); int sx=Math.max(3,Math.min(w-box-3,cx+arm+4)),sy=Math.min(h-16,cy+arm+3);
        g.fill(sx-2,sy-1,sx+box,sy+12,0x730d1520);g.drawString(mc.font,label,sx,sy,ink,false);
        g.fill(sx,sy+9,sx+48,sy+10,0x80586068);g.fill(sx,sy+9,sx+STATE.energy()*48/100,sy+10,ink);
    }
    @SubscribeEvent public static void commands(RegisterClientCommandsEvent e){
        LiteralArgumentBuilder<CommandSourceStack> root=LiteralArgumentBuilder.literal("polaris");
        root.executes(ctx->report("light | hud | sway | breath | support | dynamic | audio | reload"));
        for(String key:new String[]{"light","hud","sway","breath","support","dynamic","audio","reload"}){
            root.then(LiteralArgumentBuilder.<CommandSourceStack>literal(key).executes(ctx->{
                LocalPrefs.init();boolean ok=true;String v;
                switch(key){
                    case "light"->v="light="+(LocalPrefs.light=!LocalPrefs.light);
                    case "hud"->v="hud="+(LocalPrefs.hud=!LocalPrefs.hud);
                    case "sway"->v="sway="+(LocalPrefs.sway=!LocalPrefs.sway);
                    case "breath"->v="breath="+(LocalPrefs.breathe=!LocalPrefs.breathe);
                    case "support"->v="support="+(LocalPrefs.support=!LocalPrefs.support);
                    case "audio"->v="audio="+(LocalPrefs.audio=!LocalPrefs.audio);
                    case "dynamic"->v="dynamic="+(LocalPrefs.dynamic=!LocalPrefs.dynamic);
                    default->{ok=LocalPrefs.load();v="reload";}
                }
                if(!key.equals("reload"))ok=LocalPrefs.save();
                return report(v+(ok?"":" (не удалось прочесть/сохранить файл)"));
            }));
        }
        e.getDispatcher().register(root);
    }
    private static int report(String s){LocalPlayer p=Minecraft.getInstance().player;if(p!=null)p.sendSystemMessage(Component.literal("Север-24 · "+s));return 1;}
}
