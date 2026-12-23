package dev.kordon.p047;
import java.util.*;import net.minecraft.network.FriendlyByteBuf;import net.minecraft.server.level.ServerPlayer;import net.minecraftforge.api.distmarker.Dist;import net.minecraftforge.fml.DistExecutor;import net.minecraftforge.network.*;import net.minecraftforge.network.simple.SimpleChannel;import net.minecraftforge.common.util.FakePlayer;
public final class Net {
 static final String VERSION="047.2"; static final SimpleChannel CH=NetworkRegistry.newSimpleChannel(Mod047.key("system047"),()->VERSION,VERSION::equals,VERSION::equals);
 public record Key(UUID id,long session,long seq,int code) {}
 public record Cue(int entity,UUID id,long session,String event,int mode,int ammo,float heat,long deadline,long serverTick,int phase,boolean supported,long actionSeq){}
 public record Material(double x,double y,double z,int kind){}
 static void init(){
  CH.registerMessage(2,Material.class,(p,b)->{b.writeDouble(p.x);b.writeDouble(p.y);b.writeDouble(p.z);b.writeByte(p.kind);},b->new Material(b.readDouble(),b.readDouble(),b.readDouble(),b.readUnsignedByte()),(p,s)->{var c=s.get();c.enqueueWork(()->DistExecutor.unsafeRunWhenOn(Dist.CLIENT,()->()->GameAudio047.impact(p)));c.setPacketHandled(true);},Optional.of(NetworkDirection.PLAY_TO_CLIENT));
  CH.registerMessage(0,Key.class,(p,b)->{b.m_130077_(p.id);b.writeLong(p.session);b.m_130103_(p.seq);b.writeByte(p.code);},b->new Key(b.m_130259_(),b.readLong(),b.m_130258_(),b.readUnsignedByte()),(p,s)->{var c=s.get();var sender=c.getSender();if(sender!=null)c.enqueueWork(()->Driver.dispatch(sender,p));c.setPacketHandled(true);},Optional.of(NetworkDirection.PLAY_TO_SERVER));
  CH.registerMessage(1,Cue.class,(p,b)->{b.m_130130_(p.entity);b.m_130077_(p.id);b.writeLong(p.session);b.m_130072_(p.event,40);b.writeByte(p.mode);b.writeByte(p.ammo);b.writeFloat(p.heat);b.writeLong(p.deadline);b.writeLong(p.serverTick);b.writeByte(p.phase);b.writeBoolean(p.supported);b.m_130103_(p.actionSeq);},b->new Cue(b.m_130242_(),b.m_130259_(),b.readLong(),b.m_130136_(40),b.readUnsignedByte(),b.readUnsignedByte(),b.readFloat(),b.readLong(),b.readLong(),b.readUnsignedByte(),b.readBoolean(),b.m_130258_()),(p,s)->{var c=s.get();c.enqueueWork(()->DistExecutor.unsafeRunWhenOn(Dist.CLIENT,()->()->Client047.cue(p)));c.setPacketHandled(true);},Optional.of(NetworkDirection.PLAY_TO_CLIENT));
 }
 static void material(net.minecraft.server.level.ServerLevel w,net.minecraft.world.phys.Vec3 at,int kind){if(w.m_6907_().isEmpty())return;var loc=new PacketDistributor.TargetPoint(at.f_82479_,at.f_82480_,at.f_82481_,26,w.m_46472_());CH.send(PacketDistributor.NEAR.with(()->loc),new Material(at.f_82479_,at.f_82480_,at.f_82481_,kind));}
 static void input(Key k){CH.sendToServer(k);}
 static void emit(ServerPlayer p,Cue c){if(p instanceof FakePlayer)return;CH.send(PacketDistributor.TRACKING_ENTITY_AND_SELF.with(()->p),c);}
}
