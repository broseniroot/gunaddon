package dev.kordon.p047;
import java.util.UUID;import com.tacz.guns.entity.EntityKineticBullet;import com.tacz.guns.resource.pojo.data.gun.GunData;import com.tacz.guns.api.item.IGun;import com.tacz.guns.util.EntityUtil;import com.tacz.guns.util.TacHitResult;import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import net.minecraft.server.level.ServerLevel;import net.minecraft.server.level.ServerPlayer;import net.minecraft.world.item.ItemStack;import net.minecraft.world.entity.Entity;import net.minecraft.world.entity.player.Player;import net.minecraft.world.phys.*;import net.minecraft.core.BlockPos;import net.minecraft.core.particles.ParticleTypes;import net.minecraftforge.registries.ForgeRegistries;import net.minecraftforge.eventbus.api.*;import net.minecraftforge.fml.common.Mod;
public final class Pulse047 extends EntityKineticBullet {
 final Machine.Mode mode;final UUID serial;final ServerPlayer owner047;final ServerLevel world047;final ItemStack origin;final Vec3 start047;int spent;BlockPos lastPaid;
 public Pulse047(ServerLevel world,ServerPlayer p,ItemStack s,Machine.Mode mode,UUID serial,int skin,GunData data){super(world,p,s,mode==Machine.Mode.ECLIPSE?ItemState.RARE:ItemState.STD,ItemState.GUN,IGun.getIGunOrNull(s).getGunDisplayId(s),false,data,data.getBulletData());this.mode=mode;this.serial=serial;owner047=p;world047=world;origin=s;start047=p.m_146892_();}
 /** Grid cells only, bounded to one native TaCZ game tick; never asks Minecraft to load terrain. */
 @Override protected void onBulletTick(){
  if(owner047.m_213877_()||owner047.m_284548_()!=world047){m_146870_();return;}
  Vec3 a=m_20182_(),d=m_20184_(),end=a.m_82549_(d);double dx=d.f_82479_,dy=d.f_82480_,dz=d.f_82481_;
  if(!Double.isFinite(d.m_82553_())||d.m_82553_()>18||a.m_82554_(start047)>256){m_146870_();return;}
  int x=(int)Math.floor(a.f_82479_),y=(int)Math.floor(a.f_82480_),z=(int)Math.floor(a.f_82481_);int sx=Double.compare(dx,0),sy=Double.compare(dy,0),sz=Double.compare(dz,0);
  double tx=first(a.f_82479_,dx,x,sx),ty=first(a.f_82480_,dy,y,sy),tz=first(a.f_82481_,dz,z,sz);double ddx=step(dx),ddy=step(dy),ddz=step(dz);Vec3 last=a;
  // Resolve native Minecraft entity candidates once per tick, never once per traversed block.
  var candidate=EntityUtil.findEntityOnPath(this,a,end);double hitDistance=candidate==null?Double.POSITIVE_INFINITY:a.m_82554_(candidate.getHitPos());
  for(int i=0;i<64;i++){var pos=new BlockPos(x,y,z);double t=Math.min(tx,Math.min(ty,tz)),f=Math.min(1,t);
    if(world047.m_7726_().m_7131_(x>>4,z>>4)==null||!world047.m_6857_().m_61937_(pos)){m_146870_();return;}
    var state=world047.m_8055_(pos);Vec3 next=a.m_82549_(d.m_82490_(f));BlockHitResult block=null;
    if(!state.m_60795_())block=state.m_60812_(world047,pos).m_83220_(a,end,pos);
    Vec3 limit=block==null?next:block.m_82450_();
    if(candidate!=null&&hitDistance<a.m_82554_(limit)-1e-7){entity(candidate,a,end);return;}
    if(block!=null&& !pos.equals(lastPaid)){
      var bid=ForgeRegistries.BLOCKS.getKey(state.m_60734_());int c=bid==null?0:Settings.MATERIALS.getOrDefault(bid.toString(),0);
      if(mode!=Machine.Mode.ECLIPSE||c<=0||state.m_155947_()||spent+c>Settings.R.budget||!Permission047.allows(owner047,pos)){
        // Only a tiny material effect; do not pass into native optional world-mutating mod handlers.
        effect(block.m_82450_(),state,bid);m_146870_();return;
      }
      spent+=c;lastPaid=pos;effect(block.m_82450_(),state,bid);
    }
    if(candidate!=null&&hitDistance<=a.m_82554_(next)+1e-7){entity(candidate,a,end);return;}
    if(t>=1)return;
    // Advance all axes sharing the same boundary; never loop on an exact cube corner.
    if(tx<=t+1e-12){x+=sx;tx+=ddx;}if(ty<=t+1e-12){y+=sy;ty+=ddy;}if(tz<=t+1e-12){z+=sz;tz+=ddz;}last=next;
  }m_146870_();
 }
 private boolean entity(EntityKineticBullet.EntityResult result,Vec3 a,Vec3 b){Entity victim=result.getEntity();if(victim==owner047)return false;
  if((spent>0&&!Permission047.allows(owner047,victim.m_20183_()))||(victim instanceof Player other&&!owner047.m_7099_(other))){m_146870_();return true;}
  // Native TaCZ resets the target's hurt immunity internally: do not invoke it during the protected part of that window.
  if(victim.f_19802_<=10){this.onHitEntity(new TacHitResult(result),a,b);}m_146870_();return true;}
 private static double step(double x){return x==0?Double.POSITIVE_INFINITY:Math.abs(1/x);}
 private static double first(double x,double d,int block,int sign){return d==0?Double.POSITIVE_INFINITY:((sign>0?block+1:block)-x)/d;}
 private void effect(Vec3 at,net.minecraft.world.level.block.state.BlockState state,net.minecraft.resources.ResourceLocation id){Net.material(world047,at,Surface047.of(id==null?"":id.m_135815_()));world047.m_8767_(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.f_123794_,state),at.f_82479_,at.f_82480_,at.f_82481_,2,.035,.035,.035,.012);}
 @Override public float getDamage(Vec3 v){var r=Settings.R;return mode==Machine.Mode.NEEDLE?r.needleHP:mode==Machine.Mode.ECHO?r.echoHP:Math.max(1,r.eclipseHP-spent*10);}
}
