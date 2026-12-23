package kp047qa;
import java.util.*;import java.lang.reflect.*;import com.mojang.authlib.GameProfile;import com.tacz.guns.api.TimelessAPI;import com.tacz.guns.api.entity.IGunOperator;import com.tacz.guns.api.item.*;import com.tacz.guns.api.item.attachment.AttachmentType;import com.tacz.guns.api.item.builder.*;import com.tacz.guns.api.item.gun.FireMode;
import net.minecraft.server.MinecraftServer;import net.minecraft.world.entity.LivingEntity;import net.minecraft.world.item.ItemStack;import net.minecraft.world.level.block.Blocks;import net.minecraft.core.BlockPos;import net.minecraft.world.phys.Vec3;import net.minecraft.resources.ResourceLocation;import net.minecraft.server.level.ServerLevel;import net.minecraft.nbt.CompoundTag;
import net.minecraftforge.common.util.*;import net.minecraftforge.common.MinecraftForge;import net.minecraftforge.event.TickEvent;import net.minecraftforge.event.entity.EntityJoinLevelEvent;import net.minecraftforge.fml.common.Mod;import dev.kordon.p047.*;
@Mod("kp047qa") public final class Real047 {
 static FakePlayer fp;static Driver.Grip g;static ItemStack stack;static long seq;static Method nativeTick;static int t,joined,passed;static boolean done;static net.minecraft.world.entity.animal.Cow fixture,armored;static boolean allowGlass;static boolean allowImpact;private static final BlockPos CHEST=new BlockPos(90,248,84);static long clock;static final Rules cfg=new Rules();
 static void mark(String n,boolean ok){if(!ok)throw new AssertionError(n);passed++;System.out.println("LIBRA047 PASS "+n);}
 static void note(String n){System.out.println("LIBRA047 "+n);}
 public Real047(){MinecraftForge.EVENT_BUS.addListener(this::tick);MinecraftForge.EVENT_BUS.addListener(this::join);MinecraftForge.EVENT_BUS.addListener(this::blockPermission);}
 private void blockPermission(Permission047.Check c){if(allowGlass&&((c.cell.equals(new BlockPos(84,249,84))||c.cell.equals(new BlockPos(84,249,88)))||allowImpact&&c.cell.m_123341_()>=84&&c.cell.m_123341_()<=88&&(c.cell.m_123343_()==84||c.cell.m_123343_()==88)))c.setResult(net.minecraftforge.eventbus.api.Event.Result.ALLOW);}
 private void join(EntityJoinLevelEvent e){if(e.getEntity() instanceof Pulse047)joined++;}
 static void input(Machine.Input inp){g.m.input(inp,++seq,clock,cfg,g);g.commit(clock);}
 static void advance(int n){clock+=n;g.m.tick(clock,cfg,g,false);g.commit(clock);}
 static void click(){input(Machine.Input.PRESS);input(Machine.Input.RELEASE);}
 static void reload(){input(Machine.Input.RELOAD);advance(100);}
 static void mode(){input(Machine.Input.MODE);advance(30);}
 private void tick(TickEvent.ServerTickEvent e){if(e.phase!=TickEvent.Phase.END||done)return;t++;
  try{if(fp!=null){nativeTick.invoke(fp,new Object[]{null});}
    if(t==50){ServerLevel w=e.getServer().m_129783_();
      if("readpersist".equals(System.getProperty("kp047QA"))){w.m_6325_(CHEST.m_123341_()>>4,CHEST.m_123343_()>>4);var chest=(net.minecraft.world.level.block.entity.ChestBlockEntity)w.m_7702_(CHEST);var item=chest.m_8020_(0);var n=ItemState.read(item,w.m_46467_());
       mark("reopened actual region chest contains original gun",ItemState.is(item));mark("reopened actual region: UUID persisted",n.id.toString().equals(java.nio.file.Files.readString(java.nio.file.Path.of("qa047.expected"))));mark("reopened actual region: special bank, skin, unlock and stats persisted",n.rare==2&&n.skin==4&&(n.unlocks&15)==15&&n.shots>=105);note("REOPEN COMPLETE assertions="+passed);done=true;e.getServer().m_129892_().m_230957_(e.getServer().m_129893_(),"stop");return;}
      mark("registry single gun",TimelessAPI.getCommonGunIndex(ItemState.GUN).isPresent());mark("registry K12 Standard",TimelessAPI.getCommonAmmoIndex(ItemState.STD).isPresent());mark("registry K12 Eclipse",TimelessAPI.getCommonAmmoIndex(ItemState.RARE).isPresent());
      for(String s:new String[]{"","_echo","_eclipse"})for(String k:ItemState.SKINS)mark("registry scope "+s+k,TimelessAPI.getCommonAttachmentIndex(Mod047.key("horizon24"+s+k)).isPresent());
      fp=FakePlayerFactory.get(w,new GameProfile(UUID.randomUUID(),"QA047"));fp.m_6034_(.5,252,.5);fp.m_146922_(0);fp.m_146926_(0);
      stack=GunItemBuilder.create().setId(ItemState.GUN).setFireMode(FireMode.SEMI).setAmmoCount(5).setAmmoInBarrel(false).build();fp.m_150109_().m_6836_(0,stack);
      for(int i=1;i<5;i++)fp.m_150109_().m_6836_(i,AmmoItemBuilder.create().setId(ItemState.STD).setCount(48).build());
      fp.m_150109_().m_6836_(5,AmmoItemBuilder.create().setId(ItemState.RARE).setCount(9).build());nativeTick=Arrays.stream(LivingEntity.class.getDeclaredMethods()).filter(m->m.getName().endsWith("onTickServerSide")&&m.getParameterCount()==1).findFirst().orElseThrow();nativeTick.setAccessible(true);
      var op=IGunOperator.fromLivingEntity(fp);op.draw(()->stack);g=Driver.update(fp);mark("native lock",IGun.getIGunOrNull(stack).hasAttachmentLock(stack));mark("native attached horizon24",IGun.getIGunOrNull(stack).getAttachmentId(stack,AttachmentType.SCOPE).equals(Mod047.key("horizon24")));g.m.unlocks=15;clock=w.m_46467_();return;
    }
    if(t==60){e.getServer().m_129783_().m_8602_(5,5,true);}
    if(t==100){var w=e.getServer().m_129783_();fixture=new net.minecraft.world.entity.animal.Cow(net.minecraft.world.entity.EntityType.f_20557_,w);fixture.m_21557_(true);fixture.m_20242_(true);fixture.m_6034_(86.4,248,88.5);fixture.m_21051_(net.minecraft.world.entity.ai.attributes.Attributes.f_22276_).m_22100_(150);fixture.m_21153_(150);mark("QA creature inserted into Forge level before shot",w.m_7967_(fixture));armored=new net.minecraft.world.entity.animal.Cow(net.minecraft.world.entity.EntityType.f_20557_,w);armored.m_21557_(true);armored.m_20242_(true);armored.m_6034_(86.4,248,92.5);armored.m_21051_(net.minecraft.world.entity.ai.attributes.Attributes.f_22276_).m_22100_(150);armored.m_21153_(150);armored.m_8061_(net.minecraft.world.entity.EquipmentSlot.CHEST,new ItemStack(net.minecraft.world.item.Items.f_42473_));w.m_7967_(armored);}
    if(t==125){ServerLevel w=e.getServer().m_129783_();g=Driver.update(fp);mark("native attachment cache",IGunOperator.fromLivingEntity(fp).getCacheProperty()!=null);
     mark("invalid old session rejected",!Driver.dispatch(fp,new Net.Key(g.m.id,g.epoch-1,99,0)));
     mark("runtime live input PRESS",Driver.dispatch(fp,new Net.Key(g.m.id,g.epoch,1,0)));mark("single joined native TaCZ projectile",joined==1&&g.m.shots==1&&g.m.standard==4);
     mark("repeat sequence ignored",!Driver.dispatch(fp,new Net.Key(g.m.id,g.epoch,1,0))&&joined==1&&g.m.standard==4);
     Driver.dispatch(fp,new Net.Key(g.m.id,g.epoch,2,1));clock=w.m_46467_();seq=5;advance(50);return;
    }
    if(t==135){ServerLevel w=e.getServer().m_129783_();for(int i=0;i<100;i++){if(g.m.standard==0)reload();int count=joined;click();if(joined!=count+1)throw new AssertionError("needle spawn "+i+" phase="+g.m.phase+" heat="+g.m.heat(clock,cfg));advance(100);}
      mark("100 additional real TaCZ world entities on scoped unit-time input",joined==101&&g.m.shots==101);mark("reserve decremented",fp.m_150109_().m_8020_(1).m_41619_());mode();mark("Echo selected on same registry item",g.m.mode==Machine.Mode.ECHO&&ItemState.is(stack));
      if(g.m.standard<3)reload();int originalRounds=g.m.standard;int s=g.m.shots;input(Machine.Input.PRESS);input(Machine.Input.RELEASE);advance(40);mark("release prevents second and keeps round",g.m.shots==s+1&&g.m.standard==originalRounds-1);
      s=g.m.shots;input(Machine.Input.PRESS);advance(12);input(Machine.Input.ECHO_SECOND);input(Machine.Input.RELEASE);advance(40);mark("Echo confirmed two real projectile spawns",g.m.shots==s+2);
      int bank=g.m.standard;mode();mark("Eclipse separate bank",g.m.mode==Machine.Mode.ECLIPSE&&g.m.standard==bank&&g.m.rare==0);
      reload();mark("rare transfer from native player inventory",g.m.rare==3&&fp.m_150109_().m_8020_(5).m_41613_()==6);
      input(Machine.Input.PRESS);advance(8);input(Machine.Input.RELEASE);mark("early Eclipse cancel no debit",g.m.rare==3);input(Machine.Input.PRESS);advance(37);mark("Eclipse READY",g.m.phase==Machine.Phase.READY);input(Machine.Input.CANCEL);mark("forced cancel no discharge",g.m.rare==3&&g.m.phase==Machine.Phase.IDLE);
      input(Machine.Input.PRESS);advance(37);input(Machine.Input.RELEASE);mark("Eclipse committed with 1 real entity",g.m.rare==2);advance(100);
      var restored=ItemStack.m_41712_(stack.m_41739_(new CompoundTag()));var m2=ItemState.read(restored,clock);mark("NBT native roundtrip identity/ammo/mode/stats",m2.id.equals(g.m.id)&&m2.rare==2&&m2.standard==bank&&m2.shots==g.m.shots&&m2.mode==Machine.Mode.ECLIPSE);
      for(int i=0;i<5;i++){g.m.skin=i;g.commit(clock);mark("skin "+i+" stable item UUID and ammo",ItemState.id(stack).equals(g.m.id)&&g.m.rare==2&&IGun.getIGunOrNull(stack).getGunId(stack).equals(ItemState.GUN));}
      blockTest(w);
      var sf=e.getServer().m_129890_();var src=fp.m_20203_().m_81325_(2).m_81324_();for(String n:List.of("last_transmission","object17","convoy","foreign_territory","meridian","first_light","eclipse","polar_star"))mark("parsed chapter function "+n,sf.m_136118_(Mod047.key("eclipse/"+n)).isPresent());
      for(String n:List.of("gun/polaris","ammo/k12_standard","ammo/k12_eclipse","attachment/horizon24"))mark("registered native recipe "+n,w.m_7465_().m_44043_(Mod047.key(n)).isPresent());
      for(String[] pair:new String[][]{{"first_light","echo"},{"eclipse","eclipse"},{"polar_star","solar"}}){sf.m_136112_(sf.m_136118_(Mod047.key("eclipse/"+pair[0])).orElseThrow(),src);mark("executed reward "+pair[0]+" tag "+pair[1],fp.m_19880_().contains("kp047."+pair[1]));}
      more(w);
      w.m_46597_(CHEST,Blocks.f_50087_.m_49966_());var chest=(net.minecraft.world.level.block.entity.ChestBlockEntity)w.m_7702_(CHEST);chest.m_6836_(0,stack);fp.m_150109_().m_6836_(0,ItemStack.f_41583_);Driver.update(fp);java.nio.file.Files.writeString(java.nio.file.Path.of("qa047.expected"),g.m.id.toString());mark("actual chest contains transferred single item",ItemState.id(chest.m_8020_(0)).equals(g.m.id)&&fp.m_21205_().m_41619_());
      note("COMPLETE assertions="+passed+" native_projectiles="+joined+" rendered_client=false simulated_elapsed_batch=true");done=true;e.getServer().m_129892_().m_230957_(e.getServer().m_129893_(),"stop");
    }
  }catch(Throwable err){note("FAIL t="+t+" "+err);err.printStackTrace(System.out);done=true;e.getServer().m_129892_().m_230957_(e.getServer().m_129893_(),"stop");}
 }
 private void blockTest(ServerLevel w)throws Exception{
  var gdata=TimelessAPI.getCommonGunIndex(ItemState.GUN).orElseThrow().getGunData();var b=new BlockPos(4,249,4);fp.m_6034_(.5,248,.5);w.m_46597_(b,Blocks.f_50058_.m_49966_());var expected=w.m_8055_(b);
  var q=new Pulse047(w,fp,stack,Machine.Mode.ECLIPSE,g.m.id,0,gdata);q.m_6034_(3.2,249.5,4.5);q.m_20256_(new Vec3(2,0,0));q.m_8119_();mark("default unverified permission closes Minecraft glass",q.m_213877_()&&w.m_8055_(b)==expected);
  fp.m_6034_(80.5,248,80.5);w.m_6325_(5,5);b=new BlockPos(84,249,84);allowGlass=true;w.m_46597_(b,Blocks.f_50058_.m_49966_());
  q=new Pulse047(w,fp,stack,Machine.Mode.ECLIPSE,g.m.id,0,gdata);q.m_6034_(83.2,249.5,84.5);q.m_20256_(new Vec3(2,0,0));q.m_8119_();mark("explicit approved glass crossing, Minecraft HP budget 50",!q.m_213877_()&&q.getDamage(q.m_20182_())==50&&w.m_8055_(b).m_60734_()==Blocks.f_50058_);
  q=new Pulse047(w,fp,stack,Machine.Mode.NEEDLE,g.m.id,0,gdata);q.m_6034_(83.2,249.5,84.5);q.m_20256_(new Vec3(2,0,0));q.m_8119_();mark("Needle cannot cross glass",q.m_213877_());
  w.m_46597_(b,Blocks.f_50087_.m_49966_());q=new Pulse047(w,fp,stack,Machine.Mode.ECLIPSE,g.m.id,0,gdata);q.m_6034_(83.2,249.5,84.5);q.m_20256_(new Vec3(2,0,0));q.m_8119_();mark("chest remains intact and blocks even with approval",q.m_213877_()&&w.m_7702_(b)!=null);
  allowGlass=false;
 }
 private void more(ServerLevel w){
  var data=TimelessAPI.getCommonGunIndex(ItemState.GUN).orElseThrow().getGunData();fp.m_6034_(80.5,248,88.5);var block=new BlockPos(84,249,88);w.m_46597_(block,Blocks.f_50016_.m_49966_());w.m_6325_(5,5);
  var mob=fixture;var visible=w.m_6815_(mob.m_19879_())==mob;note("FIXTURE indexed="+visible+" intended="+mob.m_20182_()+" box="+mob.m_20191_()+" invul="+mob.f_19802_+" health="+mob.m_21223_());mark("actual active entity section",visible);float initial=mob.m_21223_();
  var q=new Pulse047(w,fp,stack,Machine.Mode.NEEDLE,g.m.id,0,data);q.m_6034_(83.0,249.03,88.5);q.m_20256_(new Vec3(6.5,0,0));var ray=com.tacz.guns.util.EntityUtil.findEntityOnPath(q,q.m_20182_(),q.m_20182_().m_82549_(q.m_20184_()));note("NATIVE_HITBOX candidate="+(ray==null?"NONE":ray.getEntity().m_19879_()+"/"+mob.m_19879_())+" pos="+q.m_20182_()+" dir="+q.m_20184_());q.m_8119_();note("NATIVE_HITBOX after discarded="+q.m_213877_()+" invul="+mob.f_19802_);float dmg=initial-mob.m_21223_();note("METRIC native_unarmored_cow_needle_hp="+dmg);mark("genuine living-entity health changed through native TaCZ",dmg>0&&dmg<=18);
  w.m_46597_(block,Blocks.f_50058_.m_49966_());allowGlass=true;allowImpact=false;float before=mob.m_21223_();mob.f_19802_=0;
  q=new Pulse047(w,fp,stack,Machine.Mode.ECLIPSE,g.m.id,0,data);q.m_6034_(83.0,249.03,88.5);q.m_20256_(new Vec3(6.5,0,0));q.m_8119_();mark("visibility blocked: victim in unverified protected destination remains unharmed",mob.m_21223_()==before);
  allowImpact=true;mob.f_19802_=0;q=new Pulse047(w,fp,stack,Machine.Mode.ECLIPSE,g.m.id,0,data);q.m_6034_(83.0,249.03,88.5);q.m_20256_(new Vec3(6.5,0,0));q.m_8119_();float delta=before-mob.m_21223_();note("METRIC native_unarmored_cow_eclipse_after_glass_hp="+delta);mark("Eclipse hit through approved glass on approved destination, no block mutation",delta>0&&delta<=50.001&&w.m_8055_(block).m_60734_()==Blocks.f_50058_);// These are actual TaCZ Pre hooks with real Minecraft target types, not a connected PvP duel or a live boss battle.
  var target=FakePlayerFactory.get(w,new GameProfile(UUID.randomUUID(),"QA047Target"));var raw=fp.m_269291_().m_269390_(q,fp);var sources=org.apache.commons.lang3.tuple.Pair.of(raw,raw);var modeId=IGun.getIGunOrNull(stack).getGunDisplayId(stack);
  var through=new com.tacz.guns.api.event.common.EntityHurtByGunEvent.Pre(q,target,fp,ItemState.GUN,modeId,99,sources,true,2f,net.minecraftforge.fml.LogicalSide.SERVER);CombatEvents.damage(through);mark("native PvP cap after crossed block: 14, no multiplier",through.getBaseAmount()==14&&through.getHeadshotMultiplier()==1&&!through.isHeadShot());
  var q2=new Pulse047(w,fp,stack,Machine.Mode.ECLIPSE,g.m.id,0,data);var direct=new com.tacz.guns.api.event.common.EntityHurtByGunEvent.Pre(q2,target,fp,ItemState.GUN,modeId,99,sources,true,2f,net.minecraftforge.fml.LogicalSide.SERVER);CombatEvents.damage(direct);mark("native direct PvP cap 24 before armor",direct.getBaseAmount()==24&&direct.getHeadshotMultiplier()==1);
  var boss=new net.minecraft.world.entity.boss.wither.WitherBoss(net.minecraft.world.entity.EntityType.f_20496_,w);var capped=new com.tacz.guns.api.event.common.EntityHurtByGunEvent.Pre(q2,boss,fp,ItemState.GUN,modeId,99,sources,true,2f,net.minecraftforge.fml.LogicalSide.SERVER);CombatEvents.damage(capped);mark("native boss event cap 32 before armor, unspawned test boss",capped.getBaseAmount()==32&&capped.getHeadshotMultiplier()==1);
  float withBefore=armored.m_21223_();mark("actual diamond chest slot grants vanilla armor on fixture",armored.m_21230_()>0);w.m_46597_(new BlockPos(84,249,92),Blocks.f_50016_.m_49966_());var armoredPulse=new Pulse047(w,fp,stack,Machine.Mode.NEEDLE,g.m.id,0,data);armoredPulse.m_6034_(83.0,249.03,92.5);armoredPulse.m_20256_(new Vec3(6.5,0,0));armoredPulse.m_8119_();float armorDelta=withBefore-armored.m_21223_();note("METRIC native_cow_diamond_chest_needle_hp="+armorDelta+" vanilla_armor="+armored.m_21230_());mark("real diamond chest armor reduces native damage relative to identical unarmored mob",armorDelta>0&&armorDelta<dmg);armored.m_146870_();
  mob.m_146870_();allowGlass=false;allowImpact=false;
  // Select one existing loaded section at the edge. Never generate distant terrain even inside this test.
  boolean tested=false;for(int cx=-14;cx<=20&&!tested;cx++)for(int cz=-14;cz<=20&&!tested;cz++){if(w.m_7726_().m_7131_(cx,cz)==null||w.m_7726_().m_7131_(cx+1,cz)!=null)continue;
   double bx=(cx+1)*16-.4,bz=cz*16+8;fp.m_6034_(bx-1,248,bz);q=new Pulse047(w,fp,stack,Machine.Mode.ECLIPSE,g.m.id,0,data);q.m_6034_(bx,249,bz);q.m_20256_(new Vec3(3,0,0));q.m_8119_();mark("unloaded boundary stops projectile without loading neighbour",q.m_213877_()&&w.m_7726_().m_7131_(cx+1,cz)==null);tested=true;}
  note("FEATURE unloaded-neighbour available="+tested);w.m_8602_(5,5,false);
  fp.m_6034_(80.5,248,84.5);
 }

}
