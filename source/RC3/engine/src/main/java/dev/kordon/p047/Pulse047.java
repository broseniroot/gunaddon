package dev.kordon.p047;
import java.util.UUID;import com.tacz.guns.entity.EntityKineticBullet;import com.tacz.guns.resource.pojo.data.gun.GunData;import com.tacz.guns.api.item.IGun;import com.tacz.guns.util.EntityUtil;import com.tacz.guns.util.TacHitResult;import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import net.minecraft.server.level.ServerLevel;import net.minecraft.server.level.ServerPlayer;import net.minecraft.world.item.ItemStack;import net.minecraft.world.entity.Entity;import net.minecraft.world.entity.player.Player;import net.minecraft.world.phys.*;import net.minecraft.core.BlockPos;import net.minecraft.core.particles.ParticleTypes;import net.minecraftforge.registries.ForgeRegistries;import net.minecraftforge.eventbus.api.*;import net.minecraftforge.fml.common.Mod;
public final class Pulse047 extends EntityKineticBullet {
 final Machine.Mode mode;final UUID serial;final ServerPlayer owner047;final ServerLevel world047;final ItemStack origin;final Vec3 start047;int spent;BlockPos lastPaid;
 public Pulse047(ServerLevel world,ServerPlayer p,ItemStack s,Machine.Mode mode,UUID serial,int skin,GunData data){super(world,p,s,mode==Machine.Mode.ECLIPSE?ItemState.RARE:ItemState.STD,ItemState.GUN,IGun.getIGunOrNull(s).getGunDisplayId(s),false,data,data.getBulletData());this.mode=mode;this.serial=serial;owner047=p;world047=world;origin=s;start047=p.getEyePosition();}
 /** Grid cells only, bounded to one native TaCZ game tick; never asks Minecraft to load terrain. */
 @Override protected void onBulletTick(){
  if(owner047.isRemoved()||owner047.serverLevel()!=world047){discard();return;}
  Vec3 a=position(),d=getDeltaMovement(),end=a.add(d);double dx=d.x,dy=d.y,dz=d.z;
  if(!Double.isFinite(d.length())||d.length()>18||a.distanceTo(start047)>256){discard();return;}
  int x=(int)Math.floor(a.x),y=(int)Math.floor(a.y),z=(int)Math.floor(a.z);int sx=Double.compare(dx,0),sy=Double.compare(dy,0),sz=Double.compare(dz,0);
  double tx=first(a.x,dx,x,sx),ty=first(a.y,dy,y,sy),tz=first(a.z,dz,z,sz);double ddx=step(dx),ddy=step(dy),ddz=step(dz);Vec3 last=a;
  // Resolve native Minecraft entity candidates once per tick, never once per traversed block.
  var candidate=EntityUtil.findEntityOnPath(this,a,end);double hitDistance=candidate==null?Double.POSITIVE_INFINITY:a.distanceTo(candidate.getHitPos());
  for(int i=0;i<64;i++){var pos=new BlockPos(x,y,z);double t=Math.min(tx,Math.min(ty,tz)),f=Math.min(1,t);
    if(world047.getChunkSource().getChunkNow(x>>4,z>>4)==null||!world047.getWorldBorder().isWithinBounds(pos)){discard();return;}
    var state=world047.getBlockState(pos);Vec3 next=a.add(d.scale(f));BlockHitResult block=null;
    if(!state.isAir())block=state.getCollisionShape(world047,pos).clip(a,end,pos);
    Vec3 limit=block==null?next:block.getLocation();
    if(candidate!=null&&hitDistance<a.distanceTo(limit)-1e-7){entity(candidate,a,end);return;}
    if(block!=null&& !pos.equals(lastPaid)){
      var bid=ForgeRegistries.BLOCKS.getKey(state.getBlock());int c=bid==null?0:Settings.MATERIALS.getOrDefault(bid.toString(),0);
      if(mode!=Machine.Mode.ECLIPSE||c<=0||state.hasBlockEntity()||spent+c>Settings.R.budget||!Permission047.allows(owner047,pos)){
        // Only a tiny material effect; do not pass into native optional world-mutating mod handlers.
        effect(block.getLocation(),state,bid);discard();return;
      }
      spent+=c;lastPaid=pos;effect(block.getLocation(),state,bid);
    }
    if(candidate!=null&&hitDistance<=a.distanceTo(next)+1e-7){entity(candidate,a,end);return;}
    if(t>=1)return;
    // Advance all axes sharing the same boundary; never loop on an exact cube corner.
    if(tx<=t+1e-12){x+=sx;tx+=ddx;}if(ty<=t+1e-12){y+=sy;ty+=ddy;}if(tz<=t+1e-12){z+=sz;tz+=ddz;}last=next;
  }discard();
 }
 private boolean entity(EntityKineticBullet.EntityResult result,Vec3 a,Vec3 b){Entity victim=result.getEntity();if(victim==owner047)return false;
  if((spent>0&&!Permission047.allows(owner047,victim.blockPosition()))||(victim instanceof Player other&&!owner047.canHarmPlayer(other))){discard();return true;}
  // Native TaCZ resets the target's hurt immunity internally: do not invoke it during the protected part of that window.
  if(victim.invulnerableTime<=10){this.onHitEntity(new TacHitResult(result),a,b);}discard();return true;}
 private static double step(double x){return x==0?Double.POSITIVE_INFINITY:Math.abs(1/x);}
 private static double first(double x,double d,int block,int sign){return d==0?Double.POSITIVE_INFINITY:((sign>0?block+1:block)-x)/d;}
 private void effect(Vec3 at,net.minecraft.world.level.block.state.BlockState state,net.minecraft.resources.ResourceLocation id){Net.material(world047,at,Surface047.of(id==null?"":id.getPath()));world047.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK,state),at.x,at.y,at.z,2,.035,.035,.035,.012);}
 @Override public float getDamage(Vec3 v){var r=Settings.R;return mode==Machine.Mode.NEEDLE?r.needleHP:mode==Machine.Mode.ECHO?r.echoHP:Math.max(1,r.eclipseHP-spent*10);}
}
