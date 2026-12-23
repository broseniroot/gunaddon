package dev.kordon.p047;
import java.util.*;import com.tacz.guns.client.sound.GunSoundInstance;import com.tacz.guns.init.ModSounds;import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.client.Minecraft;import net.minecraft.client.player.LocalPlayer;import net.minecraft.core.BlockPos;import net.minecraft.world.entity.Entity;import net.minecraft.world.phys.Vec3;import net.minecraft.resources.ResourceLocation;import net.minecraft.sounds.SoundSource;import net.minecraftforge.registries.ForgeRegistries;import net.minecraftforge.api.distmarker.Dist;import net.minecraftforge.event.entity.EntityJoinLevelEvent;import net.minecraftforge.eventbus.api.SubscribeEvent;import net.minecraftforge.fml.common.Mod;
/** Recorded assets only. All clips resolve through the TaCZ tacz_sounds loader. Finite, local, one-shot foley: no acoustic simulation. */
@Mod.EventBusSubscriber(modid="kordon_precision",value=Dist.CLIENT,bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class GameAudio047{
 private record Soon(long tick,Vec3 pos,String key,float volume,int range){}
 private static final ArrayList<Soon> pending=new ArrayList<>(24);private static final ArrayList<EntityKineticBullet> visible=new ArrayList<>(12);private static long audioTick=Long.MIN_VALUE;private static int used;
 private static final java.util.Map<String,ResourceLocation> soundIds=new java.util.HashMap<>();
 static void reset(){pending.clear();visible.clear();used=0;audioTick=Long.MIN_VALUE;}
 private static ResourceLocation id(String s){return soundIds.computeIfAbsent(s,a->Mod047.key("polaris/"+a));}
 /** Fixed-coordinate native sound (not a fake game entity). Local playback stays centered; remote playback is panned. */
 static final class Fixed extends GunSoundInstance{
  Fixed(Entity e,ResourceLocation key,Vec3 at,float v,float pitch,int range,boolean local){super(ModSounds.GUN.get(),SoundSource.PLAYERS,1,pitch,e,range,key,false,local,true);
   if(!local){this.f_119575_=at.f_82479_;this.f_119576_=at.f_82480_;this.f_119577_=at.f_82481_;}
   var me=Minecraft.m_91087_().f_91074_;double distance=me==null||local?0:me.m_146892_().m_82554_(at);float fall=(float)Math.max(0,1-distance/Math.max(1,range));this.f_119573_=Math.min(1,Math.max(0,v))*fall*fall;}
 }
 private static GunSoundInstance place(Entity e,ResourceLocation key,Vec3 at,float gain,float pitch,int range,boolean local){
  if(!Settings.sound.get()||gain<=0||e==null)return null;var mc=Minecraft.m_91087_();var p=mc.f_91074_;if(p==null||mc.f_91073_==null||(!local&&p.m_146892_().m_82554_(at)>range))return null;
  long tick=mc.f_91073_.m_46467_();if(audioTick!=tick){used=0;audioTick=tick;}if(++used>16)return null;var sound=new Fixed(e,key,at,(float)(gain*Settings.volume.get()),pitch,range,local);mc.m_91106_().m_120367_(sound);return sound;
 }
 public static GunSoundInstance mechanism(Entity e,ResourceLocation id,float vol,float pitch,int range){return e==null?null:place(e,id,e.m_20182_(),(float)(vol*Settings.actionVolume.get()),pitch,range,e==Minecraft.m_91087_().f_91074_);}
 static void play(Entity e,String name,float volume,int radius){boolean local=e==Minecraft.m_91087_().f_91074_;place(e,id(name),e.m_20182_(),volume,1,radius,local);}
 private static void extra(long at,Vec3 p,String key,float gain,int range){if(pending.size()<24)pending.add(new Soon(at,p,key,gain,range));}
 static void playShotExtras(Entity actor,int mode,long eventId){
  var mc=Minecraft.m_91087_();var w=mc.f_91073_;var me=mc.f_91074_;if(w==null||me==null||!Settings.ambience.get()||!Settings.sound.get()||me.m_20280_(actor)>48*48)return;
  long n=w.m_46467_();var pos=actor.m_20183_();if(!w.m_46805_(pos))return;
  if(!w.m_45527_(pos)){extra(n+3,actor.m_20182_(),"interior_reflection",.23f,38);}
  else if(pos.m_123342_()>=108){extra(n+7,actor.m_20182_(),"mountain_echo",.28f,48);}
  if(me.m_20280_(actor)>16*16)return;var floor=pos.m_7495_();if(!w.m_46805_(floor))return;var state=w.m_8055_(floor);if(state.m_60795_())return;var bid=ForgeRegistries.BLOCKS.getKey(state.m_60734_());int k=Surface047.of(bid==null?"":bid.m_135815_());String name=Surface047.casing[k];
  if((k==Surface047.METAL||k==Surface047.STONE)&&(eventId&1)!=0)name+="_2";
  extra(n+(mode==0?22:mode==2?39:12),new Vec3(actor.m_20185_(),actor.m_20186_()+.13,actor.m_20189_()),name,.43f,15);
 }
 static void impact(Net.Material e){
  var mc=Minecraft.m_91087_();var w=mc.f_91073_;var me=mc.f_91074_;if(w==null||me==null||!Settings.ambience.get()||!Surface047.valid(e.kind()))return;
  Vec3 p=new Vec3(e.x(),e.y(),e.z());if(!w.m_46805_(BlockPos.m_274446_(p))||me.m_146892_().m_82554_(p)>26)return;
  place(me,id(Surface047.impact[e.kind()]),p,(float)(.38*Settings.worldVolume.get()),1,26,false);
 }
 @SubscribeEvent public static void visible(EntityJoinLevelEvent e){if(e.getLevel().m_5776_()&&e.getEntity() instanceof EntityKineticBullet q&&ItemState.GUN.equals(q.getGunId())&&visible.size()<12)visible.add(q);}
 static void tick(LocalPlayer p){long n=p.m_9236_().m_46467_();if(!Settings.ambience.get()||!Settings.sound.get()){pending.clear();visible.clear();return;}
  for(int i=pending.size()-1;i>=0;i--){var q=pending.get(i);if(q.tick>n)continue;pending.remove(i);if(n-q.tick>12)continue;place(p,id(q.key),q.pos,(float)(q.volume*Settings.worldVolume.get()),1,q.range,false);}
  Vec3 eye=p.m_146892_();for(int i=visible.size()-1;i>=0;i--){var q=visible.get(i);if(q.m_213877_()||q.m_9236_()!=p.m_9236_()||q.m_19749_()==p||q.f_19797_>50){visible.remove(i);continue;}Vec3 v=q.m_20184_(),start=q.m_20182_();double vv=v.m_82556_();if(vv<=.001)continue;
   double u=Math.max(0,Math.min(1,eye.m_82546_(start).m_82526_(v)/vv));Vec3 near=start.m_82549_(v.m_82490_(u));if(eye.m_82557_(near)<=6.25&&q.f_19797_>0){place(p,id("flyby"),near,(float)(.55*Settings.worldVolume.get()),1,7,false);visible.remove(i);}}
 }
 private GameAudio047(){}
}
