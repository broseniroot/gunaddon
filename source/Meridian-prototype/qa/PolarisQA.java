package kordonqa;
import java.util.UUID;
import java.util.Arrays;
import java.lang.reflect.Method;
import net.minecraft.world.entity.LivingEntity;
import com.mojang.authlib.GameProfile;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.util.time.GunTime;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.entity.ShootResult;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.builder.AmmoItemBuilder;
import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.api.item.gun.FireMode;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.common.util.FakePlayerFactory;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.common.Mod;
@Mod("kordonprecisionqa")
public final class PolarisQA {
 private static final ResourceLocation GUN=new ResourceLocation("kordon_precision","polaris");
 private static final ResourceLocation SCOPE=new ResourceLocation("kordon_precision","sever24");
 private static final ResourceLocation AMMO=new ResourceLocation("kordon_precision","aurora_cell");
 private int t, next=120, phase, rounds, waitCount;
 private boolean finished;
 private Method nativeTick;
 private FakePlayer fp, control;
 private IGunOperator ctrl;
 private IGunOperator op;
 private ItemStack stack;
 private IGun gun;
 static void log(String s){System.out.println("POLARIS_NQA "+s);}
 public PolarisQA(){MinecraftForge.EVENT_BUS.addListener(this::tick);}
 private void tick(TickEvent.ServerTickEvent e){
  if(e.phase!=TickEvent.Phase.END || finished)return;
  ++t;
  try {
   if(fp!=null){
    fp.m_6034_(0.5,250.0,0.5);
    nativeTick.invoke(fp,new Object[]{null});
    if(control!=null)nativeTick.invoke(control,new Object[]{null});
   }
   if(t>=next) step(e.getServer());
  } catch(Throwable ex) {
   finished=true;log("ERROR "+ex);ex.printStackTrace(System.out);
  }
 }
 private void step(MinecraftServer s) throws Exception {
  if(phase==0){
   boolean g=TimelessAPI.getCommonGunIndex(GUN).isPresent(), a=TimelessAPI.getCommonAmmoIndex(AMMO).isPresent(), o=TimelessAPI.getCommonAttachmentIndex(SCOPE).isPresent();
   log("INDEX gun="+g+" ammo="+a+" scope="+o);
   if(!g||!a||!o){finished=true;return;}
   nativeTick=Arrays.stream(LivingEntity.class.getDeclaredMethods()).filter(m->m.getName().endsWith("onTickServerSide")&&m.getParameterCount()==1).findFirst().orElseThrow();
   nativeTick.setAccessible(true);log("NATIVE_TICK "+nativeTick.getName());
   fp=FakePlayerFactory.get(s.m_129783_(),new GameProfile(UUID.fromString("9a2a78a8-37ac-4b00-a8bd-1074b1285e5c"),"PolarisQA"));
   fp.m_6034_(0.5,250.0,0.5);
   stack=GunItemBuilder.create().setId(GUN).setFireMode(FireMode.SEMI).setAmmoCount(4).setAmmoInBarrel(true).putAttachment(AttachmentType.SCOPE,SCOPE).build();
   fp.m_150109_().m_6836_(0,stack);
   fp.m_150109_().m_6836_(1,AmmoItemBuilder.create().setId(AMMO).setCount(24).build());
   op=IGunOperator.fromLivingEntity(fp);gun=IGun.getIGunOrNull(stack);
   log("BUILD magazine="+gun.getCurrentAmmoCount(stack)+" chamber="+gun.hasBulletInBarrel(stack)+" scope_id="+gun.getAttachmentId(stack,AttachmentType.SCOPE));
   op.draw(()->stack);
   control=FakePlayerFactory.get(s.m_129783_(),new GameProfile(UUID.fromString("9a2a78a8-37ac-4b00-a8bd-1074b1285e5d"),"PolarisCtrl"));
   control.m_6034_(5.5,250.0,0.5);
   ItemStack stock=GunItemBuilder.create().setId(new ResourceLocation("tacz","ai_awp")).setFireMode(FireMode.SEMI).setAmmoCount(4).setAmmoInBarrel(true).build();
   control.m_150109_().m_6836_(0,stock);
   ctrl=IGunOperator.fromLivingEntity(control);ctrl.draw(()->stock);
   phase=1;next=t+28;return;
  }
  if(phase==1){
   ShootResult shot=op.shoot(()->-45F,()->0F);
   if((shot==ShootResult.COOL_DOWN||shot==ShootResult.IS_DRAWING||shot==ShootResult.IS_BOLTING||shot==ShootResult.IS_RELOADING)&&waitCount++<12){
    if(waitCount==1)log("SHOT_WAIT #"+(rounds+1)+" "+shot);
    next=t+5;return;
   }
   waitCount=0;
   if(rounds<2)log("CONTROL_AWP_SHOT #"+(rounds+1)+" "+ctrl.shoot(()->-45F,()->0F));
   log("SHOT #"+(rounds+1)+" result="+shot+" magazine="+gun.getCurrentAmmoCount(stack)+" chamber="+gun.hasBulletInBarrel(stack));
   if(shot!=ShootResult.SUCCESS){finished=true;return;}
   rounds++;phase=2;next=t+19;return;
  }
  if(phase==2){
   if(rounds==5){log("EMPTY_CHECK "+op.shoot(()->-45F,()->0F));op.reload();phase=3;next=t+92;return;}
   log("PRE_BOLT #"+rounds+" result="+op.shoot(()->-45F,()->0F));
   op.bolt();if(rounds==1){ctrl.bolt();log("A_B_CLOCK polaris="+op.getDataHolder().boltTimestamp+" awp="+ctrl.getDataHolder().boltTimestamp+" tacz="+GunTime.nowMillis()+" unix="+System.currentTimeMillis());}phase=1;next=t+30;return;
  }
  if(phase==3){
   log("EMPTY_RELOAD end magazine="+gun.getCurrentAmmoCount(stack)+" chamber="+gun.hasBulletInBarrel(stack)+" state="+op.getSynReloadState().getStateType());
   if(!gun.hasBulletInBarrel(stack))op.bolt();
   phase=4;next=t+31;return;
  }
  if(phase==4){
   ShootResult shot=op.shoot(()->-45F,()->0F);if((shot==ShootResult.IS_BOLTING||shot==ShootResult.IS_RELOADING||shot==ShootResult.COOL_DOWN)&&waitCount++<12){next=t+5;return;}
   waitCount=0;log("POST_RELOAD_SHOT "+shot);
   phase=5;next=t+19;return;
  }
  if(phase==5){
   op.bolt();phase=6;next=t+31;return;
  }
  if(phase==6){
   log("BEFORE_TACTICAL magazine="+gun.getCurrentAmmoCount(stack)+" chamber="+gun.hasBulletInBarrel(stack));
   op.reload();phase=7;next=t+70;return;
  }
  log("TACTICAL_RELOAD end magazine="+gun.getCurrentAmmoCount(stack)+" chamber="+gun.hasBulletInBarrel(stack)+" state="+op.getSynReloadState().getStateType());
  finished=true;
 }
}
