package org.meridian.ribbon14;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.tacz.guns.client.renderer.item.GunItemRendererWrapper;
import net.minecraft.client.*;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.*;
import net.minecraft.client.renderer.texture.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.*;
import org.joml.Vector3f;
import static org.meridian.ribbon14.LayerClock.*;
/** Finite client-only transparent particle. Its endpoints are authored decorative coordinates:
 * no target, block query, raycast or dependency on a projectile. */
final class Ribbon extends Particle {
 private static final ResourceLocation[] IDs=new ResourceLocation[NAMES.length];
 private static final java.util.ArrayList<java.lang.ref.WeakReference<Ribbon>> ACTIVE=new java.util.ArrayList<>(16);
 static {for(int n=0;n<16;n++)ACTIVE.add(null);}
 static {for(int i=0;i<NAMES.length;i++) IDs[i]=new ResourceLocation("kordon_ribbon14","fx/"+NAMES[i]);}
 private final Point base,forward,right;private final int ownerId;
 private final long stamp; private final boolean minimal;private int ticks;
 private final float[][] uv;
 static void show(Entity actor,long stamp){
  Minecraft mc=Minecraft.m_91087_();ClientLevel world=mc.f_91073_;
  if(world==null||actor==null||actor.m_9236_()!=world||mc.f_91074_==null||mc.f_91074_.m_20280_(actor)>4096.0) return;
  int detail=mc.f_91066_.m_231929_().m_231551_().ordinal();if(detail>=2)return;
  int slot=-1;for(int i=0;i<ACTIVE.size();i++){var ref=ACTIVE.get(i);Ribbon a=ref==null?null:ref.get();if(a==null||a.f_107208_!=world||!a.m_107276_()){if(ref!=null)ACTIVE.set(i,null);if(slot<0)slot=i;}else if(a.ownerId==actor.m_19879_()&&a.stamp==stamp)return;}
  if(slot<0)return;
  Vec3 gaze=actor.m_20154_(),eye=actor.m_146892_();Point f=point(gaze).unit(new Point(0,0,1));
  Point rr=f.cross(Y).unit(new Point(-Math.cos(Math.toRadians(actor.m_146908_())),0,-Math.sin(Math.toRadians(actor.m_146908_()))));
  Point uu=rr.cross(f).unit(Y);
  double side=.22,up=-.16,depth=.85;
  if(actor==mc.f_91074_&&mc.f_91066_.m_92176_().m_90612_()){
   // Previous rendered model's visual socket; never read or modify a gameplay position.
   Vector3f v=GunItemRendererWrapper.muzzleRenderOffset;
   if(v!=null&&Float.isFinite(v.x)&&Float.isFinite(v.y)&&Float.isFinite(v.z)&&-v.z>.25f&&-v.z<3.5f&&Math.abs(v.x)<1.4&&Math.abs(v.y)<1.4){side=v.x;up=v.y;depth=-v.z;}
  }
  Point b=point(eye).offset(rr,side).offset(uu,up).offset(f,depth);
  var atlasTexture=mc.m_91097_().m_118506_(TextureAtlas.f_118260_);
  if(!(atlasTexture instanceof TextureAtlas atlas))return;
  float[][] coords=new float[4][4];for(int i=0;i<4;i++){TextureAtlasSprite tile=atlas.m_118316_(IDs[i]);coords[i][0]=tile.m_118409_();coords[i][1]=tile.m_118410_();coords[i][2]=tile.m_118411_();coords[i][3]=tile.m_118412_();}
  Ribbon a=new Ribbon(world,b,f,rr,actor.m_19879_(),stamp,detail>0,coords);
  ACTIVE.set(slot,new java.lang.ref.WeakReference<>(a));mc.f_91061_.m_107344_(a);
 }
 Ribbon(ClientLevel world,Point b,Point f,Point rr,int id,long stamp,boolean reduced,float[][] coords){super(world,b.x,b.y,b.z);
  this.base=b;uv=coords;forward=f;right=rr;ownerId=id;this.stamp=stamp;minimal=reduced;
  Point s=b.offset(f,-.18),e=b.offset(f,4.25);
  m_107259_(new AABB(Math.min(s.x,e.x)-.72,Math.min(s.y,e.y)-.72,Math.min(s.z,e.z)-.72,Math.max(s.x,e.x)+.72,Math.max(s.y,e.y)+.72,Math.max(s.z,e.z)+.72));
 }
 @Override public void m_5989_(){if(++ticks>=67)m_107274_();}
 @Override public ParticleRenderType m_7556_(){return ParticleRenderType.f_107433_;}
 static Point point(Vec3 v){return new Point(v.f_82479_,v.f_82480_,v.f_82481_);}
 private static void vertex(VertexConsumer out,Point p,float u,float v,float a){out.m_5483_(p.x,p.y,p.z).m_85950_(1,1,1,a).m_7421_(u,v).m_86008_(0x000A0000).m_85969_(0x00F000F0).m_5601_(0,1,0).m_5752_();}
 private static void quad(VertexConsumer out,Point a,Point b,Point side,double half,float u0,float u1,float v0,float v1,float alpha){
  vertex(out,a.offset(side,-half),u0,v0,alpha);vertex(out,a.offset(side,half),u0,v1,alpha);vertex(out,b.offset(side,half),u1,v1,alpha);vertex(out,b.offset(side,-half),u1,v0,alpha);
 }
 @Override public void m_5744_(VertexConsumer out,Camera cam,float partial){
  // Vanilla CUSTOM-particle pattern. Use the built-in entity_no_outline blend: it preserves low alpha, depth and world fog.
  var type=net.minecraft.client.renderer.RenderType.m_110482_(TextureAtlas.f_118260_);
  var buf=Minecraft.m_91087_().m_91269_().m_110104_();
  emit(buf.m_6299_(type),point(cam.m_90583_()),partial);buf.m_109912_(type);
 }
 void emit(VertexConsumer out,Point c,float partial){
  double seconds=(ticks+partial)/20.;Point near=base.sub(c);
  Point side=forward.cross(new Point(-near.x,-near.y,-near.z)).unit(right);
  // Fixed longitudinal span is deliberately short and independent from the game contact point.
  Point eyeDir=near.unit(forward);double projected=forward.cross(eyeDir).len();
  double dist=near.len(),along=forward.x*eyeDir.x+forward.y*eyeDir.y+forward.z*eyeDir.z;
  double projectedSpan=4.05*projected*dist/Math.max(.35,dist+4.05*Math.max(0,along));
  double half=Math.max(.024,Math.min(.86,.31*projectedSpan));if(dist<.36)half=Math.min(half,.065);
  for(int i=0;i<4;i++){
   float alpha=opacity(seconds,i);if(alpha<.008f||(minimal&&i==3))continue;
   Point n=near;
   if(i==0)n=n.offset(Y,.030+.055*Math.min(1,seconds*2));if(i==3)n=n.offset(Y,-.022*Math.min(seconds,2));
   Point a=n.offset(forward,-.13),m=n,b=n.offset(forward,4.05);
   double h=half*(i==0?1+.10*Math.min(1,seconds):1);
   boolean animated=i==0||i==3;
   double phase=animated?Math.min(11,Math.max(0,seconds/(i==0?.67:2.47)*11)):0;
   int first=(int)Math.floor(phase);
   for(int pass=0;pass<(animated&&first<11?2:1);pass++){
    float weight=(!animated||first==11)?1:(float)(pass==0?1-(phase-first):phase-first);if(weight<.001f)continue;
    float[] rect=uv[i];float u0=rect[0],u1=rect[1],v0=rect[2],v1=rect[3];
    if(animated){int index=first+pass,col=index%4,row=index/4;
     float du=u1-u0,dv=v1-v0;u1=u0+du*(col*324+321.5f)/1296f;u0+=du*(col*324+2.5f)/1296f;
     v1=v0+dv*(row*132+129.5f)/400f;v0+=dv*(row*132+2.5f)/400f;
    }
    float um=u0+(u1-u0)*.125f;float weightAlpha=weight*alpha*(i==1?.97f:i==2?.74f:i==3?.56f:1f);
    quad(out,a,m,side,h,u0,um,v0,v1,weightAlpha);quad(out,m,b,side,h,um,u1,v0,v1,weightAlpha);
   }
  }
 }
}
