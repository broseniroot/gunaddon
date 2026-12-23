package dev.kordon.p047;
import java.util.*;import java.util.concurrent.ThreadLocalRandom;
import com.tacz.guns.api.TimelessAPI;import com.tacz.guns.api.entity.IGunOperator;import com.tacz.guns.api.item.*;import com.tacz.guns.api.event.common.*;
import net.minecraft.server.level.ServerPlayer;import net.minecraft.world.item.ItemStack;import net.minecraft.network.chat.Component;
import net.minecraftforge.event.TickEvent;import net.minecraftforge.event.entity.player.PlayerEvent;import net.minecraftforge.event.server.ServerStoppedEvent;import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.eventbus.api.*;import net.minecraftforge.fml.common.Mod;import net.minecraftforge.common.util.FakePlayer;import com.mojang.brigadier.builder.LiteralArgumentBuilder;import net.minecraft.commands.CommandSourceStack;
@Mod.EventBusSubscriber(modid="kordon_precision",bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class Driver{
 static final Map<UUID,Grip> active=new HashMap<>();
 public static final class Grip implements Machine.World{
   final ServerPlayer p;final ItemStack stack;public final Machine m;public final long epoch=ThreadLocalRandom.current().nextLong();
   long breathUntil,breathAfter,lastPose=-1;int heldAimTicks;private boolean slowed;
   long limitTick=-1;int edges;final ArrayList<String> pending=new ArrayList<>(4);
   Grip(ServerPlayer p,ItemStack s,long n){this.p=p;stack=s;m=ItemState.read(s,n);m.unlocks|=playerUnlocks(p);if((m.unlocks&m.mask())==0||m.mode==Machine.Mode.ECHO&&!Settings.R.enableEcho||m.mode==Machine.Mode.ECLIPSE&&!Settings.R.enableEclipse)m.mode=m.desired=Machine.Mode.NEEDLE;m.equip(n,Settings.R,this);}
   public boolean support(){var w=p.m_284548_();var below=p.m_20183_().m_7495_();if(!w.m_46805_(below)||w.m_8055_(below).m_60812_(w,below).m_83281_())return false;return p.m_20096_()&&p.m_20184_().m_165925_()<.0025&&(p.m_6047_()||IGunOperator.fromLivingEntity(p).getDataHolder().isCrawling);}
   public boolean breathe(boolean start,long n,Rules r){if(!start){if(breathUntil>n){breathUntil=0;breathAfter=n+r.breathRest;return true;}return false;}
    if(!r.enableBreath||n<breathAfter||!IGunOperator.fromLivingEntity(p).getSynIsAiming())return false;breathUntil=n+r.breathMax;breathAfter=breathUntil+r.breathRest;return true;}
   private void movement(boolean want){if(slowed==want)return;var a=p.m_21051_(net.minecraft.world.entity.ai.attributes.Attributes.f_22279_);if(a==null)return;
    var id=UUID.fromString("5d4cc265-0747-4029-adde-e0c202e6f047");a.m_22120_(id);if(want)a.m_22118_(new net.minecraft.world.entity.ai.attributes.AttributeModifier(id,"Kordon 047: preparing",Math.max(-.95,Math.min(0.,Settings.R.movePrep-1.)),net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.MULTIPLY_TOTAL));slowed=want;}
   public int load(Machine.Mode mode,int target){
     if(target<1)return 0;var inventory=p.m_150109_();int taken=0;
     for(int i=0;i<inventory.m_6643_()&&taken<target;i++){var a=inventory.m_8020_(i);if(a.m_41619_())continue;var ai=IAmmo.getIAmmoOrNull(a);if(ai==null||! (mode==Machine.Mode.ECLIPSE?ItemState.RARE:ItemState.STD).equals(ai.getAmmoId(a)))continue;
      int move=Math.min(a.m_41613_(),target-taken);a.m_41774_(move);taken+=move;}
     if(taken>0)inventory.m_6596_();return taken;
   }
   public boolean shot(Machine.Mode mode,boolean second){
     var level=p.m_284548_();if(stack!=p.m_21205_()||!p.m_6084_()||p.m_5833_())return false;
     var op=IGunOperator.fromLivingEntity(p);var idx=TimelessAPI.getCommonGunIndex(ItemState.GUN).orElse(null);
     if(idx==null||op.getCacheProperty()==null)return false;
     var q=new Pulse047(level,p,stack,mode,m.id,m.skin,idx.getGunData()); 
     // Unitless, fixed Minecraft motion; no external target inputs, physical ammunition data or homing.
     q.m_6034_(p.m_20185_(),p.m_20188_()-.09,p.m_20189_());var d=p.m_20154_();var r=Settings.R;float spread=m.bipod?r.spreadSupport:op.getDataHolder().isCrawling?r.spreadProne:p.m_6047_()?r.spreadCrouch:p.m_20184_().m_165925_()>.01?r.spreadMoving:r.spreadStanding;boolean breathing=breathUntil>level.m_46467_();spread*=1+View047.fatigue(heldAimTicks,m.bipod,op.getDataHolder().isCrawling,p.m_6047_(),breathing,r);if(breathing)spread*=.5f;q.m_6686_(d.f_82479_,d.f_82480_,d.f_82481_,8f,spread);return level.m_7967_(q);
   }
   public void pulse(String x){if(pending.size()<8)pending.add(x);}
   public void commit(long n){movement(m.phase==Machine.Phase.PREPARING||m.phase==Machine.Phase.READY);ItemState.save(stack,m,epoch);var note=stack.m_41698_(ItemState.DATA);for(String ev:pending){String msg=switch(ev){case "mode_locked"->"LOCKED";case "empty_trigger","no_ammo"->"NO AMMO";case "not_ready"->"STANDBY";default->null;};if(msg!=null){note.m_128359_("Notice",msg);note.m_128356_("NoticeUntil",n+26);}}p.m_150109_().m_6596_();for(String event:pending)Net.emit(p,new Net.Cue(p.m_19879_(),m.id,epoch,event,m.mode.ordinal(),m.magazine(),m.heat(n,Settings.R),m.deadline,n,m.phase.ordinal(),m.bipod,m.seq));pending.clear();}
 }
 static int playerUnlocks(ServerPlayer p){return 1|(p.m_19880_().contains("kp047.echo")?2:0)|(p.m_19880_().contains("kp047.eclipse")?4:0)|(p.m_19880_().contains("kp047.solar")?8:0);}
 public static Grip update(ServerPlayer p){
  var item=p.m_21205_();var id=p.m_20148_();var grip=active.get(id);long now=p.m_284548_().m_46467_();boolean valid=p.m_6084_()&&!p.m_5833_()&&ItemState.is(item);
  if(grip!=null&&(!valid||grip.stack!=item)){grip.m.cancel(grip);grip.commit(now);active.remove(id);grip=null;}
  if(!valid)return null;
  if(grip==null){grip=new Grip(p,item,now);active.put(id,grip);grip.commit(now);}
  if(grip.lastPose!=now){grip.lastPose=now;grip.heldAimTicks=View047.minutes(grip.heldAimTicks,IGunOperator.fromLivingEntity(p).getSynIsAiming());}
  if(grip.m.tick(now,Settings.R,grip,p.f_19789_>1.5f)||!grip.pending.isEmpty())grip.commit(now);
  return grip;
 }
 @SubscribeEvent public static void tick(TickEvent.PlayerTickEvent e){if(e.phase==TickEvent.Phase.END&&e.player instanceof ServerPlayer p)update(p);}
 public static boolean dispatch(ServerPlayer p,Net.Key k){
   if(k.code()<0||k.code()>=Machine.Input.values().length)return false;var g=update(p);if(g==null||k.session()!=g.epoch||!g.m.id.equals(k.id()))return false;
   long n=p.m_284548_().m_46467_();if(g.limitTick!=n){g.edges=0;g.limitTick=n;}if(++g.edges>10)return false;
   boolean changed=g.m.input(Machine.Input.values()[k.code()],k.seq(),n,Settings.R,g);if(changed||!g.pending.isEmpty())g.commit(n);return changed;
 }
 static void stop(ServerPlayer p){Grip g=active.remove(p.m_20148_());if(g!=null){g.m.cancel(g);g.commit(p.m_284548_().m_46467_());}}
 @SubscribeEvent public static void off(PlayerEvent.PlayerLoggedOutEvent e){if(e.getEntity() instanceof ServerPlayer p)stop(p);}
 @SubscribeEvent public static void dim(PlayerEvent.PlayerChangedDimensionEvent e){if(e.getEntity() instanceof ServerPlayer p)stop(p);}
 @SubscribeEvent public static void clone(PlayerEvent.Clone e){if(e.getOriginal() instanceof ServerPlayer p){stop(p);for(String k:List.of("echo","eclipse","solar"))if(p.m_19880_().contains("kp047."+k))e.getEntity().m_20049_("kp047."+k);}}
 @SubscribeEvent public static void end(ServerStoppedEvent e){active.clear();}
 @SubscribeEvent(priority=EventPriority.HIGHEST) public static void noStock(GunShootEvent e){if(ItemState.is(e.getGunItemStack()))e.setCanceled(true);}
 @SubscribeEvent(priority=EventPriority.HIGHEST) public static void noStockFire(GunFireEvent e){if(ItemState.is(e.getGunItemStack()))e.setCanceled(true);}
 @SubscribeEvent(priority=EventPriority.HIGHEST) public static void noStockReload(GunReloadEvent e){if(ItemState.is(e.getGunItemStack()))e.setCanceled(true);}
 @SubscribeEvent(priority=EventPriority.HIGHEST) public static void noStockMode(GunFireSelectEvent e){if(ItemState.is(e.getGunItemStack()))e.setCanceled(true);}
 @SubscribeEvent public static void commands(RegisterCommandsEvent e){
  var base=LiteralArgumentBuilder.<CommandSourceStack>literal("polaris047");var unlock=LiteralArgumentBuilder.<CommandSourceStack>literal("unlock").requires(s->s.m_6761_(2));
  for(String n:List.of("echo","eclipse","solar"))unlock.then(LiteralArgumentBuilder.<CommandSourceStack>literal(n).executes(c->{var p=c.getSource().m_81375_();p.m_20049_("kp047."+n);var g=update(p);if(g!=null){g.m.unlocks|=playerUnlocks(p);g.commit(p.m_284548_().m_46467_());}return 1;}));base.then(unlock);
  var skins=LiteralArgumentBuilder.<CommandSourceStack>literal("skin");List<String> names=List.of("object047","white","dark","rust","solar");for(int i=0;i<names.size();i++){final int sid=i;skins.then(LiteralArgumentBuilder.<CommandSourceStack>literal(names.get(i)).executes(c->{var p=c.getSource().m_81375_();var g=update(p);if(g==null||g.m.phase!=Machine.Phase.IDLE||(sid==4&&(g.m.unlocks&8)==0))return 0;g.m.skin=sid;g.pulse("skin_changed");g.commit(p.m_284548_().m_46467_());return 1;}));}base.then(skins);
  for(String n:List.of("bipod","cool","inspect","stats","panel"))base.then(LiteralArgumentBuilder.<CommandSourceStack>literal(n).executes(c->{var p=c.getSource().m_81375_();var g=update(p);if(g==null)return 0;if(n.equals("stats")){p.m_213846_(Component.m_237113_("КСВ-12 · "+g.m.id+" · "+g.m.mode+" · "+g.m.magazine()+" / "+g.m.cap(Settings.R)+" · "+g.m.shots+" / "+g.m.hits+" · "+Math.round(g.m.longest)+" бл."));return 1;}long n0=p.m_284548_().m_46467_(); long seq=g.m.seq;boolean did=g.m.input(n.equals("cool")?Machine.Input.MANUAL_COOL:n.equals("bipod")?Machine.Input.BIPOD:n.equals("panel")?Machine.Input.PANEL:Machine.Input.INSPECT,seq+1,n0,Settings.R,g);g.m.seq=seq;if(did||!g.pending.isEmpty())g.commit(n0);return did?1:0;}));
  e.getDispatcher().register(base);
 }
}
