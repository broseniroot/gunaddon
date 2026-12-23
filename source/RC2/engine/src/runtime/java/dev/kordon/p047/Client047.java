package dev.kordon.p047;
import java.util.*;
import com.tacz.guns.api.TimelessAPI;import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;import com.tacz.guns.api.item.IGun;import com.tacz.guns.client.input.ShootKey;import com.tacz.guns.client.sound.SoundPlayManager;
import net.minecraft.client.Minecraft;import net.minecraft.client.KeyMapping;import net.minecraft.client.player.LocalPlayer;import net.minecraft.client.gui.GuiGraphics;import net.minecraft.world.item.ItemStack;import net.minecraft.world.entity.LivingEntity;import net.minecraft.world.phys.*;import net.minecraft.core.BlockPos;import net.minecraft.world.level.ClipContext;
import net.minecraftforge.api.distmarker.Dist;import net.minecraftforge.client.event.*;import net.minecraftforge.event.TickEvent;import net.minecraftforge.eventbus.api.SubscribeEvent;import net.minecraftforge.fml.common.Mod;
/** The client emits input edges ONLY. The server creates all game items, effects and authoritative in-game hits. */
@Mod.EventBusSubscriber(modid="kordon_precision",value=Dist.CLIENT,bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class Client047 {
 private static UUID id;private static long epoch,seq;private static LocalPlayer owner;private static boolean down,requireRelease,scoped,supported,prevADS,discoveredBreath,breathing;
 private static int frames,heldAt,stepAt,zoom=-1,nextBreath,breathTicks,mode,ammo,phase;private static float thermal,recoil,sw;private static double lastFov=Double.NaN,fromFov=Double.NaN;private static long fovStart;private static long serverTick,deadline;private static KeyMapping breathKey;private static String range="—",label="";private static final Forecast047 forecast=new Forecast047();private static int fatigueTicks,echoLights,previousBand=-1;private static boolean ventOpen;private static float nightBlend;private static String queuedSupport;private static int queuedTicks;
 static String screen(int line, ItemStack stack){var w=Minecraft.m_91087_().f_91073_;return w==null?"":Panel047.get(line,stack,w.m_46467_());}
 public static float nightLevel(){return nightBlend;}
 private static final int[] COLORS={0xbee8e9,0xe8a44e,0xd5953d};private static final String[] AIM_IN={"aim_in_needle","aim_in_echo","aim_in_eclipse"};
 private static final String[] displayModes={"ИГЛА","ЭХО","ЗАТМЕНИЕ"};
 public static boolean held(){var p=Minecraft.m_91087_().f_91074_;return p!=null&&ItemState.is(p.m_21205_());}
 private static void reset(){id=null;epoch=seq=0;down=false;requireRelease=true;scoped=false;prevADS=false;zoom=-1;breathing=false;breathTicks=0;recoil=sw=0;label="";range="—";supported=false;fatigueTicks=0;echoLights=0;nightBlend=0;queuedSupport=null;queuedTicks=0;forecast.reset();previousBand=-1;ventOpen=false;Panel047.reset();GameAudio047.reset();lastFov=fromFov=Double.NaN;fovStart=0;}
 private static boolean send(Machine.Input input){if(id==null)return false;var p=Minecraft.m_91087_().f_91074_;if(p!=null&&ItemState.is(p.m_21205_())){var t=p.m_21205_().m_41783_().m_128469_(ItemState.DATA);var md=Machine.Mode.values()[ItemState.clamp(t.m_128451_("Mode"),0,2)];var ph=Machine.Phase.values()[ItemState.clamp(t.m_128451_("Phase"),0,Machine.Phase.values().length-1)];String ev=forecast.begin(input,md,ph,t.m_128451_(md==Machine.Mode.ECLIPSE?"Special":"Standard"),md==Machine.Mode.ECLIPSE?Settings.R.rareCap:Settings.R.cap,frames,seq+1);if(ev!=null)gesture(p.m_21205_(),ev);}Net.input(new Net.Key(id,epoch,++seq,input.ordinal()));return true;}
 public static boolean action(Machine.Input input){var mc=Minecraft.m_91087_();if(mc.f_91080_==null&&mc.m_91302_()&&held()){if(mc.f_91074_.m_6047_()){if(input==Machine.Input.INSPECT)input=scoped?Machine.Input.BIPOD:Machine.Input.PANEL;else if(input==Machine.Input.MODE)input=Machine.Input.MODE_PREV;}send(input);return true;}return false;}
 private static void gesture(ItemStack item,String event){var d=TimelessAPI.getGunDisplay(item).orElse(null);if(d!=null){var a=d.getAnimationStateMachine();if(a!=null&&a.getContext()!=null)a.trigger("k47:"+event);}}
 private static void play(LivingEntity p,String key,float v,int radius){GameAudio047.play(p,key,v,radius);}
 public static void cue(Net.Cue c){
  var mc=Minecraft.m_91087_();var me=mc.f_91074_;if(me==null||mc.f_91073_==null)return;
  var entity=mc.f_91073_.m_6815_(c.entity());if(!(entity instanceof LivingEntity actor))return;boolean local=actor==me;
  var item=actor.m_21205_();if(!ItemState.is(item))return;UUID iid=ItemState.id(item);if(iid!=null&&!iid.equals(c.id()))return;
  String ev=c.event();boolean shot=ev.startsWith("fire_");boolean far=!local&&me.m_20280_(actor)>64*64;
  if(local){if(id!=null&&id.equals(c.id())&&epoch!=c.session()&&!ev.equals("draw")&&!ev.equals("first_equip"))return;
   mode=ItemState.clamp(c.mode(),0,2);phase=ItemState.clamp(c.phase(),0,Machine.Phase.values().length-1);ammo=c.ammo();supported=c.supported();thermal=c.heat();deadline=c.deadline();serverTick=c.serverTick();
   if(shot)recoil=mode==2?2.8f:mode==1?1.05f:1.65f;
   if(ev.equals("no_ammo")||ev.equals("mode_locked")||ev.equals("support_missing")||ev.equals("not_ready")){label=switch(ev){case "no_ammo"->"НЕТ ПАТРОНОВ";case "support_missing"->"НЕТ ОПОРЫ";case "mode_locked"->"РЕЖИМ ЗАКРЫТ";default->"НЕ ГОТОВО";};stepAt=frames+35;}
   boolean predicted=forecast.accept(ev,frames,c.actionSeq());String undo=forecast.reject(ev,c.actionSeq());if(undo!=null&&!undo.equals(ev))gesture(item,undo);if(ev.equals("bipod_deploy")||ev.equals("bipod_retract")){queuedSupport=ev;queuedTicks=frames+20;}else if(!predicted)gesture(item,ev);
  }
  if(shot){if(Settings.flash.get()){if(local)com.tacz.guns.client.model.functional.MuzzleFlashRender.onShoot();com.tacz.guns.client.model.functional.MuzzleFlashRender.onEntityShoot(actor);}
   if(Settings.particles.get()&&!far){var v=actor.m_20154_();var a=actor.m_146892_().m_82549_(v.m_82490_(1.1)).m_82520_(0,-.14,0);int count=(int)((c.mode()==2?16:6)*Settings.particleScale.get());var rnd=java.util.concurrent.ThreadLocalRandom.current();for(int i=0;i<count;i++)actor.m_9236_().m_7106_(net.minecraft.core.particles.ParticleTypes.f_123762_,a.f_82479_+rnd.nextDouble(-.04,.04),a.f_82480_,a.f_82481_+rnd.nextDouble(-.04,.04),v.f_82479_*.025+rnd.nextDouble(-.015,.015),.02+rnd.nextDouble(.025),v.f_82481_*.025+rnd.nextDouble(-.015,.015));}
   String base="shoot_"+ev.substring(5);int variant=(int)Math.floorMod(c.serverTick()+c.entity(),3);
    GameAudio047.playShotExtras(actor,c.mode(),c.serverTick());play(actor,base+(far?"_far":variant==0?"":variant==1?"_2":"_3"),far?.87f:1f,far?150:80);
  }else if(local&&ev.equals("empty_trigger")){play(actor,"empty_trigger",.67f,8);}
  else if(!local){String name=switch(ev){case "first_equip","draw","cooling_start","cooling_end","empty_trigger","bipod_retract","bipod_deploy"->ev;case "prepare_eclipse"->"eclipse_prepare";case "ready_eclipse"->"eclipse_ready";case "cancel_eclipse"->"eclipse_cancel";case "reload_tactical","reload_empty","reload_eclipse"->"magazine_release";default->ev.startsWith("mode_")&&!ev.equals("mode_ready")?"mode_selector":null;};if(name!=null&&me.m_20280_(actor)<22*22)play(actor,name,.55f,22);}
 }
 @SubscribeEvent public static void tick(TickEvent.ClientTickEvent e){if(e.phase!=TickEvent.Phase.END)return;var mc=Minecraft.m_91087_();var p=mc.f_91074_;frames++;if(owner!=p){reset();owner=p;}if(p==null)return;GameAudio047.tick(p);
    var item=p.m_21205_();if(!ItemState.is(item)||!p.m_6084_()){if(id!=null){if(down)send(Machine.Input.CANCEL);reset();}return;}var t=item.m_41783_().m_128469_(ItemState.DATA);UUID actual=ItemState.id(item);long session=t.m_128454_("Session");if(actual==null){if(id!=null)reset();return;}
    if(!actual.equals(id)||session!=epoch){if(id!=null&&down)send(Machine.Input.CANCEL);reset();id=actual;epoch=session;}
    String timeoutEvent=forecast.expire(frames);if(timeoutEvent!=null)gesture(item,timeoutEvent);
    boolean key=ShootKey.SHOOT_KEY.m_90857_();if(mc.f_91080_!=null||!mc.m_91302_()||p.m_5833_()){if(down)send(Machine.Input.CANCEL);down=false;requireRelease=true;scoped=false;nightBlend=0;prevADS=false;recoil=0;return;}
    if(!key)requireRelease=false;boolean pressed=key&&!requireRelease;
    if(pressed&&!down){send(Machine.Input.PRESS);heldAt=frames;}if(!pressed&&down)send(Machine.Input.RELEASE);down=pressed;
    mode=ItemState.clamp(t.m_128451_("Mode"),0,2);ammo=t.m_128451_(mode==2?"Special":"Standard");phase=ItemState.clamp(t.m_128451_("Phase"),0,Machine.Phase.values().length-1);deadline=t.m_128454_("Deadline");supported=t.m_128471_("Bipod");
    if(down&&frames-heldAt==Settings.R.echoGap&&mode==1)send(Machine.Input.ECHO_SECOND);
    long now=p.m_9236_().m_46467_();long ce=t.m_128454_("CoolEnd");float h=t.m_128457_("Heat");long ha=t.m_128454_("HeatAt");
    thermal=View047.temperature(h,ha,ce,now,Settings.R);int band=thermal>=90?3:thermal>=70?2:thermal>=40?1:0;boolean cooling=phase==Machine.Phase.COOLING.ordinal();boolean shouldVent=band>=2&&!cooling&&mode!=2;
    if(shouldVent!=ventOpen){gesture(item,(previousBand<0?"heat_sync_":"heat_vent_")+(shouldVent?"open":"close"));ventOpen=shouldVent;}if(previousBand>=0&&previousBand<3&&band>=3)play(p,"overheat_warning",.53f,10);previousBand=band;
    if((cooling||thermal>=70)&&Settings.particles.get()&&Settings.particleScale.get()>0&&frames%Math.max(5,Math.round(7/Settings.particleScale.get().floatValue()))==0){Vec3 v=p.m_20154_();Vec3 a=p.m_146892_().m_82549_(v.m_82490_(.8)).m_82520_(0,-.16,0);p.m_9236_().m_7106_(net.minecraft.core.particles.ParticleTypes.f_123762_,a.f_82479_,a.f_82480_,a.f_82481_,0,.012,0);}
    echoLights=View047.echoLights(ammo,Machine.Phase.values()[phase],t.m_128471_("EchoHeld"),t.m_128471_("EchoSecond"));
    if(queuedSupport!=null){if(frames>queuedTicks)queuedSupport=null;else if(supported==queuedSupport.equals("bipod_deploy")){gesture(item,queuedSupport);queuedSupport=null;}}
    var op=IClientPlayerGunOperator.fromLocalPlayer(p);scoped=op.isAim()&&op.getClientAimingProgress(1f)>.70f&&mc.f_91066_.m_92176_().m_90612_();boolean intent=op.isAim();if(intent!=prevADS)gesture(item,intent?AIM_IN[mode]:"aim_out");prevADS=intent;fatigueTicks=View047.minutes(fatigueTicks,intent);if(!scoped||!Settings.night.get()){nightBlend=0;}else if(frames%4==0){var w=p.m_9236_();nightBlend=w.m_46805_(p.m_20183_())&&w.m_46803_(p.m_20183_())<=9?Settings.nightStrength.get().floatValue():0;}
    if(scoped){int z=Math.round(IGun.getIGunOrNull(item).getAimingZoom(item));if(zoom>0&&zoom!=z){gesture(item,z>zoom?"zoom_in":"zoom_out");fromFov=lastFov;fovStart=System.nanoTime();}zoom=z;if(frames%4==0)range=range(p);
      if(!discoveredBreath){discoveredBreath=true;try{var k=Class.forName("com.atsuishio.superbwarfare.init.ModKeyMappings",false,Client047.class.getClassLoader()).getField("BREATH").get(null);if(k instanceof KeyMapping b)breathKey=b;}catch(ReflectiveOperationException|LinkageError ignored){}}
      boolean b=Settings.breath.get()&&breathKey!=null&&breathKey.m_90857_()&&frames>=nextBreath&&breathTicks<Settings.R.breathMax;if(b){if(!breathing){gesture(item,"breath_hold");send(Machine.Input.BREATH_IN);}breathTicks++;}else if(breathing){send(Machine.Input.BREATH_OUT);nextBreath=frames+Settings.R.breathRest;breathTicks=0;gesture(item,"breath_recovery");}breathing=b;
      float target=breathing?.06f:supported?.14f:op.isCrawl()?.21f:p.m_6047_()?.34f:p.m_20184_().m_165925_()>.012f?.85f:.55f;target*=1+View047.fatigue(fatigueTicks,supported,op.isCrawl(),p.m_6047_(),breathing,Settings.R);sw+=(target-sw)*.21f;
    }else{if(breathing){send(Machine.Input.BREATH_OUT);nextBreath=frames+Settings.R.breathRest;breathTicks=0;}breathing=false;sw=0;zoom=-1;}recoil*=.72f;if(recoil<.005f)recoil=0;
 }
 public static float aimFactor(){return mode==2?Settings.R.goalNeedle/Settings.R.goalEclipse:mode==1?Settings.R.goalNeedle/Settings.R.goalEcho:1;}
 private static String range(LocalPlayer p){var w=p.m_9236_();Vec3 a=p.m_146892_(),d=p.m_20154_();double length=224;
    int px=Integer.MIN_VALUE,pz=0;for(int t=0;t<=224;t+=1){int x=(int)Math.floor(a.f_82479_+d.f_82479_*t)>>4,z=(int)Math.floor(a.f_82481_+d.f_82481_*t)>>4;if(x==px&&z==pz)continue;px=x;pz=z;if(!w.m_7232_(x,z)){length=Math.max(0,t-1);break;}}
    Vec3 end=a.m_82549_(d.m_82490_(length));var hit=w.m_45547_(new ClipContext(a,end,ClipContext.Block.COLLIDER,ClipContext.Fluid.NONE,p));double visible=hit.m_6662_()==HitResult.Type.MISS?length:a.m_82554_(hit.m_82450_());
    if(mode==1||mode==2){for(int lo=0;lo<visible;lo+=16){double hi=Math.min(visible,lo+16);Vec3 from=a.m_82549_(d.m_82490_(lo)),to=a.m_82549_(d.m_82490_(hi));var box=new AABB(from,to).m_82400_(.3);var ent=net.minecraft.world.entity.projectile.ProjectileUtil.m_37287_(p,from,to,box,x->x instanceof LivingEntity&&x.m_6087_()&&!x.m_5833_()&&!x.m_20177_(p)&&!x.m_20365_(p),(hi-lo)*(hi-lo));if(ent!=null)return Integer.toString((int)Math.round(a.m_82554_(ent.m_82450_())));}}
    return hit.m_6662_()==HitResult.Type.MISS?"—":Integer.toString((int)Math.round(visible));
 }
 @SubscribeEvent public static void camera(ViewportEvent.ComputeCameraAngles e){if(owner==null||id==null||!Minecraft.m_91087_().f_91066_.m_92176_().m_90612_())return;double f=frames+e.getPartialTick();float v=(float)(Settings.kick.get()*recoil);
   if(scoped&&Settings.sway.get()){e.setYaw(e.getYaw()+(float)Math.sin(f*.083)*sw*.22f);e.setPitch(e.getPitch()+(float)Math.cos(f*.107)*sw*.13f-v);}else if(v!=0)e.setPitch(e.getPitch()-v);
 }
 @SubscribeEvent(priority=net.minecraftforge.eventbus.api.EventPriority.LOWEST) public static void fov(ViewportEvent.ComputeFov e){
   if(!e.usedConfiguredFov())return;if(id==null||!scoped){lastFov=fromFov=Double.NaN;return;}double target=e.getFOV(),u=(System.nanoTime()-fovStart)/180000000.0;
   if(!Double.isNaN(fromFov)&&u>=0&&u<1){u=u*u*(3-2*u);e.setFOV(fromFov+(target-fromFov)*u);}lastFov=e.getFOV();
 }
 private static void text(GuiGraphics g,Minecraft m,String s,int x,int y,int color){g.m_280056_(m.f_91062_,s,x,y,color,false);}
 @SubscribeEvent public static void hud(RenderGuiEvent.Post e){if(id==null||!scoped||!Settings.hud.get())return;var mc=Minecraft.m_91087_();if(mc.f_91080_!=null||mc.f_91066_.f_92062_||owner==null)return;var g=e.getGuiGraphics();int w=g.m_280182_(),h=g.m_280206_(),cx=w/2,cy=h/2,r=(int)(Math.min(w,h)*.42),d=(int)(r*.64);if(r<38)return;int ink=((int)(255*Settings.brightness.get())<<24)|COLORS[mode];
   text(g,mc,displayModes[mode],cx-d,cy-(int)(r*.6),ink);String z=zoom+"×";text(g,mc,z,cx+d-mc.f_91062_.m_92895_(z),cy-(int)(r*.6),ink);
   text(g,mc,"T "+Math.round(thermal),cx-d,cy+(int)(r*.48),thermal>89?0xffe45b3e:ink);String rounds=ammo+"/"+(mode==2?Settings.R.rareCap:Settings.R.cap);text(g,mc,rounds,cx+d-mc.f_91062_.m_92895_(rounds),cy+(int)(r*.48),ink);
   String measure=range+" бл.";text(g,mc,measure,cx-mc.f_91062_.m_92895_(measure)/2,cy+(int)(r*.31),ink);String state=frames<stepAt?label:phase==Machine.Phase.PREPARING.ordinal()?"ПОДГОТОВКА":phase==Machine.Phase.READY.ordinal()?"ГОТОВО":phase==Machine.Phase.COOLING.ordinal()?"ОХЛАЖДЕНИЕ":supported?"ОПОРА":breathing?"ВДОХ":"";text(g,mc,state,cx-mc.f_91062_.m_92895_(state)/2,cy+(int)(r*.65),ink);
   int a=Math.max(8,(int)(r*.10));if(mode==1){for(int i=0;i<2;i++){int bx=cx+(i==0?-7:4);g.m_280509_(bx,cy+a,bx+3,cy+a+2,(echoLights&(1<<i))!=0?ink:0xff584735);}}else if(mode==2){int filled=phase==Machine.Phase.READY.ordinal()?20:phase==Machine.Phase.PREPARING.ordinal()?Math.max(0,Math.min(20,(int)(20*(1-(deadline-owner.m_9236_().m_46467_())/(double)Settings.R.readyTicks)))):0;for(int i=0;i<20;i++){double th=i*Math.PI/10-Math.PI/2;int x=cx+(int)Math.round(Math.cos(th)*a),y=cy+(int)Math.round(Math.sin(th)*a);g.m_280509_(x,y,x+1,y+1,i<filled?ink:0x88553823);}}else{g.m_280509_(cx-a,cy+3,cx-a+1,cy+5,ink);g.m_280509_(cx+a,cy+3,cx+a+1,cy+5,ink);}
 }
 @SubscribeEvent public static void commands(RegisterClientCommandsEvent e){var b=com.mojang.brigadier.builder.LiteralArgumentBuilder.<net.minecraft.commands.CommandSourceStack>literal("k47view");for(String verb:java.util.List.of("night","foley")){var t=com.mojang.brigadier.builder.LiteralArgumentBuilder.<net.minecraft.commands.CommandSourceStack>literal(verb);for(String flag:java.util.List.of("on","off"))t.then(com.mojang.brigadier.builder.LiteralArgumentBuilder.<net.minecraft.commands.CommandSourceStack>literal(flag).executes(c->{var v=verb.equals("night")?Settings.night:Settings.ambience;boolean on=flag.equals("on");v.set(on);v.save();if(!on&&verb.equals("night"))nightBlend=0;var p=Minecraft.m_91087_().f_91074_;if(p!=null)p.m_213846_(net.minecraft.network.chat.Component.m_237113_("047 · "+(verb.equals("night")?"Ночной контраст":"Звуки окружения")+": "+(on?"вкл.":"выкл.")));return 1;}));b.then(t);}e.getDispatcher().register(b);}
 private Client047(){}
}
