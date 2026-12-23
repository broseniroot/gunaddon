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
   public boolean support(){var w=p.serverLevel();var below=p.blockPosition().below();if(!w.hasChunkAt(below)||w.getBlockState(below).getCollisionShape(w,below).isEmpty())return false;return p.onGround()&&p.getDeltaMovement().horizontalDistanceSqr()<.0025&&(p.isCrouching()||IGunOperator.fromLivingEntity(p).getDataHolder().isCrawling);}
   public boolean breathe(boolean start,long n,Rules r){if(!start){if(breathUntil>n){breathUntil=0;breathAfter=n+r.breathRest;return true;}return false;}
    if(!r.enableBreath||n<breathAfter||!IGunOperator.fromLivingEntity(p).getSynIsAiming())return false;breathUntil=n+r.breathMax;breathAfter=breathUntil+r.breathRest;return true;}
   private void movement(boolean want){if(slowed==want)return;var a=p.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED);if(a==null)return;
    var id=UUID.fromString("5d4cc265-0747-4029-adde-e0c202e6f047");a.removeModifier(id);if(want)a.addTransientModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(id,"Kordon 047: preparing",Math.max(-.95,Math.min(0.,Settings.R.movePrep-1.)),net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.MULTIPLY_TOTAL));slowed=want;}
   public int load(Machine.Mode mode,int target){
     if(target<1)return 0;var inventory=p.getInventory();int taken=0;
     for(int i=0;i<inventory.getContainerSize()&&taken<target;i++){var a=inventory.getItem(i);if(a.isEmpty())continue;var ai=IAmmo.getIAmmoOrNull(a);if(ai==null||! (mode==Machine.Mode.ECLIPSE?ItemState.RARE:ItemState.STD).equals(ai.getAmmoId(a)))continue;
      int move=Math.min(a.getCount(),target-taken);a.shrink(move);taken+=move;}
     if(taken>0)inventory.setChanged();return taken;
   }
   public boolean shot(Machine.Mode mode,boolean second){
     var level=p.serverLevel();if(stack!=p.getMainHandItem()||!p.isAlive()||p.isSpectator())return false;
     var op=IGunOperator.fromLivingEntity(p);var idx=TimelessAPI.getCommonGunIndex(ItemState.GUN).orElse(null);
     if(idx==null||op.getCacheProperty()==null)return false;
     var q=new Pulse047(level,p,stack,mode,m.id,m.skin,idx.getGunData()); 
     // Unitless, fixed Minecraft motion; no external target inputs, physical ammunition data or homing.
     q.setPos(p.getX(),p.getEyeY()-.09,p.getZ());var d=p.getLookAngle();var r=Settings.R;float spread=m.bipod?r.spreadSupport:op.getDataHolder().isCrawling?r.spreadProne:p.isCrouching()?r.spreadCrouch:p.getDeltaMovement().horizontalDistanceSqr()>.01?r.spreadMoving:r.spreadStanding;boolean breathing=breathUntil>level.getGameTime();spread*=1+View047.fatigue(heldAimTicks,m.bipod,op.getDataHolder().isCrawling,p.isCrouching(),breathing,r);if(breathing)spread*=.5f;q.shoot(d.x,d.y,d.z,8f,spread);return level.addFreshEntity(q);
   }
   public void pulse(String x){if(pending.size()<8)pending.add(x);}
   public void commit(long n){movement(m.phase==Machine.Phase.PREPARING||m.phase==Machine.Phase.READY);ItemState.save(stack,m,epoch);var note=stack.getOrCreateTagElement(ItemState.DATA);for(String ev:pending){String msg=switch(ev){case "mode_locked"->"LOCKED";case "empty_trigger","no_ammo"->"NO AMMO";case "not_ready"->"STANDBY";default->null;};if(msg!=null){note.putString("Notice",msg);note.putLong("NoticeUntil",n+26);}}p.getInventory().setChanged();for(String event:pending)Net.emit(p,new Net.Cue(p.getId(),m.id,epoch,event,m.mode.ordinal(),m.magazine(),m.heat(n,Settings.R),m.deadline,n,m.phase.ordinal(),m.bipod,m.seq));pending.clear();}
 }
 static int playerUnlocks(ServerPlayer p){return 1|(p.getTags().contains("kp047.echo")?2:0)|(p.getTags().contains("kp047.eclipse")?4:0)|(p.getTags().contains("kp047.solar")?8:0);}
 public static Grip update(ServerPlayer p){
  var item=p.getMainHandItem();var id=p.getUUID();var grip=active.get(id);long now=p.serverLevel().getGameTime();boolean valid=p.isAlive()&&!p.isSpectator()&&ItemState.is(item);
  if(grip!=null&&(!valid||grip.stack!=item)){grip.m.cancel(grip);grip.commit(now);active.remove(id);grip=null;}
  if(!valid)return null;
  if(grip==null){grip=new Grip(p,item,now);active.put(id,grip);grip.commit(now);}
  if(grip.lastPose!=now){grip.lastPose=now;grip.heldAimTicks=View047.minutes(grip.heldAimTicks,IGunOperator.fromLivingEntity(p).getSynIsAiming());}
  if(grip.m.tick(now,Settings.R,grip,p.fallDistance>1.5f)||!grip.pending.isEmpty())grip.commit(now);
  return grip;
 }
 @SubscribeEvent public static void tick(TickEvent.PlayerTickEvent e){if(e.phase==TickEvent.Phase.END&&e.player instanceof ServerPlayer p)update(p);}
 public static boolean dispatch(ServerPlayer p,Net.Key k){
   if(k.code()<0||k.code()>=Machine.Input.values().length)return false;var g=update(p);if(g==null||k.session()!=g.epoch||!g.m.id.equals(k.id()))return false;
   long n=p.serverLevel().getGameTime();if(g.limitTick!=n){g.edges=0;g.limitTick=n;}if(++g.edges>10)return false;
   boolean changed=g.m.input(Machine.Input.values()[k.code()],k.seq(),n,Settings.R,g);if(changed||!g.pending.isEmpty())g.commit(n);return changed;
 }
 static void stop(ServerPlayer p){Grip g=active.remove(p.getUUID());if(g!=null){g.m.cancel(g);g.commit(p.serverLevel().getGameTime());}}
 @SubscribeEvent public static void off(PlayerEvent.PlayerLoggedOutEvent e){if(e.getEntity() instanceof ServerPlayer p)stop(p);}
 @SubscribeEvent public static void dim(PlayerEvent.PlayerChangedDimensionEvent e){if(e.getEntity() instanceof ServerPlayer p)stop(p);}
 @SubscribeEvent public static void clone(PlayerEvent.Clone e){if(e.getOriginal() instanceof ServerPlayer p){stop(p);for(String k:List.of("echo","eclipse","solar"))if(p.getTags().contains("kp047."+k))e.getEntity().addTag("kp047."+k);}}
 @SubscribeEvent public static void end(ServerStoppedEvent e){active.clear();}
 @SubscribeEvent(priority=EventPriority.HIGHEST) public static void noStock(GunShootEvent e){if(ItemState.is(e.getGunItemStack()))e.setCanceled(true);}
 @SubscribeEvent(priority=EventPriority.HIGHEST) public static void noStockFire(GunFireEvent e){if(ItemState.is(e.getGunItemStack()))e.setCanceled(true);}
 @SubscribeEvent(priority=EventPriority.HIGHEST) public static void noStockReload(GunReloadEvent e){if(ItemState.is(e.getGunItemStack()))e.setCanceled(true);}
 @SubscribeEvent(priority=EventPriority.HIGHEST) public static void noStockMode(GunFireSelectEvent e){if(ItemState.is(e.getGunItemStack()))e.setCanceled(true);}
 @SubscribeEvent public static void commands(RegisterCommandsEvent e){
  var base=LiteralArgumentBuilder.<CommandSourceStack>literal("polaris047");var unlock=LiteralArgumentBuilder.<CommandSourceStack>literal("unlock").requires(s->s.hasPermission(2));
  for(String n:List.of("echo","eclipse","solar"))unlock.then(LiteralArgumentBuilder.<CommandSourceStack>literal(n).executes(c->{var p=c.getSource().getPlayerOrException();p.addTag("kp047."+n);var g=update(p);if(g!=null){g.m.unlocks|=playerUnlocks(p);g.commit(p.serverLevel().getGameTime());}return 1;}));base.then(unlock);
  var skins=LiteralArgumentBuilder.<CommandSourceStack>literal("skin");List<String> names=List.of("object047","white","dark","rust","solar");for(int i=0;i<names.size();i++){final int sid=i;skins.then(LiteralArgumentBuilder.<CommandSourceStack>literal(names.get(i)).executes(c->{var p=c.getSource().getPlayerOrException();var g=update(p);if(g==null||g.m.phase!=Machine.Phase.IDLE||(sid==4&&(g.m.unlocks&8)==0))return 0;g.m.skin=sid;g.pulse("skin_changed");g.commit(p.serverLevel().getGameTime());return 1;}));}base.then(skins);
  for(String n:List.of("bipod","cool","inspect","stats","panel"))base.then(LiteralArgumentBuilder.<CommandSourceStack>literal(n).executes(c->{var p=c.getSource().getPlayerOrException();var g=update(p);if(g==null)return 0;if(n.equals("stats")){p.sendSystemMessage(Component.literal("КСВ-12 · "+g.m.id+" · "+g.m.mode+" · "+g.m.magazine()+" / "+g.m.cap(Settings.R)+" · "+g.m.shots+" / "+g.m.hits+" · "+Math.round(g.m.longest)+" бл."));return 1;}long n0=p.serverLevel().getGameTime(); long seq=g.m.seq;boolean did=g.m.input(n.equals("cool")?Machine.Input.MANUAL_COOL:n.equals("bipod")?Machine.Input.BIPOD:n.equals("panel")?Machine.Input.PANEL:Machine.Input.INSPECT,seq+1,n0,Settings.R,g);g.m.seq=seq;if(did||!g.pending.isEmpty())g.commit(n0);return did?1:0;}));
  e.getDispatcher().register(base);
 }
}
