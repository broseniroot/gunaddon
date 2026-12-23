package dev.kordon.precision;
import com.tacz.guns.client.sound.SoundPlayManager;
import com.tacz.guns.api.TimelessAPI;
import net.minecraft.world.item.ItemStack;
import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Cosmetic local audio only. Observes this item's existing Minecraft entities, never searches across the world. */
@Mod.EventBusSubscriber(modid=PolarisMod.ID,value=Dist.CLIENT,bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class ClientAudio {
 private static final ResourceLocation ITEM=new ResourceLocation("kordon_precision","polaris"), FLY=new ResourceLocation("kordon_precision","polaris/flyby"), BREATH=new ResourceLocation("kordon_precision","polaris/breath"), ZOOM=new ResourceLocation("kordon_precision","polaris/zoom");
 private static final int MAX=16;
 private static final EntityKineticBullet[] TRACKED=new EntityKineticBullet[MAX];
 private static final double[] xs=new double[MAX],ys=new double[MAX],zs=new double[MAX];
 private static final int[] ticks=new int[MAX];
 private static int n;
 private static void gesture(LocalPlayer p,ItemStack held,String input,ResourceLocation fallback,float volume){
    if(!LocalPrefs.audio)return;
    var disp=TimelessAPI.getGunDisplay(held).orElse(null);
    if(disp!=null){
       var m=disp.getAnimationStateMachine();
       if(m!=null && m.getContext()!=null){m.trigger(input);return;} // authored sound lives on this clip's timeline.
    }
    SoundPlayManager.playClientSound(p,fallback,volume,1f,5);
 }
 static void breath(LocalPlayer p,ItemStack held){gesture(p,held,"kordon_precision_breath_hold",BREATH,.36f);}
 static void dial(LocalPlayer p,ItemStack held){gesture(p,held,"kordon_precision_zoom_step",ZOOM,.45f);}
 @SubscribeEvent public static void onBullet(EntityJoinLevelEvent e){
    if(!(e.getEntity() instanceof EntityKineticBullet b) || !e.getLevel().isClientSide() || n>=MAX)return;
    if(!ITEM.equals(b.getGunId()))return;
    LocalPrefs.init();if(!LocalPrefs.audio)return;
    TRACKED[n]=b;xs[n]=b.getX();ys[n]=b.getY();zs[n]=b.getZ();ticks[n++]=0;
 }
 private static void remove(int i){int j=--n;TRACKED[i]=TRACKED[j];xs[i]=xs[j];ys[i]=ys[j];zs[i]=zs[j];ticks[i]=ticks[j];TRACKED[j]=null;}
 @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e){
    if(n==0 || e.phase!=TickEvent.Phase.END)return;
    LocalPlayer p=Minecraft.getInstance().player;
    for(int i=n-1;i>=0;i--){
       EntityKineticBullet b=TRACKED[i];if(p==null || b.level()!=p.level() || b.getOwner()==p || !LocalPrefs.audio || ++ticks[i]>50){remove(i);continue;}
       double x=b.getX(),y=b.getY(),z=b.getZ();
       // One tiny pass-by effect for someone else, near this camera (coordinates only of this game tick).
       if(PassSound.near(xs[i],ys[i],zs[i],x,y,z,p.getX(),p.getEyeY(),p.getZ())){
          SoundPlayManager.playClientSound(p,FLY,.46f,1f,8);remove(i);continue;
       }
       if(!b.isAlive()){remove(i);continue;}xs[i]=x;ys[i]=y;zs[i]=z;
    }
 }
}
