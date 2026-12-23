package org.meridian.ribbon14;
import java.lang.reflect.*;
import java.util.*;
import com.mojang.blaze3d.vertex.VertexConsumer;
import static org.meridian.ribbon14.LayerClock.*;
/** CPU-only actual render method and actual vanilla Particle base; NOT a launched game or a graphics-driver test. */
public final class CheckRender {
 static void ensure(boolean b){if(!b)throw new AssertionError();}
 static final class Sink implements InvocationHandler {
  final ArrayList<double[]> verts=new ArrayList<>(); double[] cur;final VertexConsumer vc=(VertexConsumer)Proxy.newProxyInstance(CheckRender.class.getClassLoader(),new Class[]{VertexConsumer.class},this);
  @Override public Object invoke(Object proxy,Method m,Object[] xs){
   switch(m.getName()){
    case "m_5483_":cur=new double[]{(double)xs[0],(double)xs[1],(double)xs[2],0,0,0};break;
    case "m_7421_":cur[3]=(float)xs[0];cur[4]=(float)xs[1];break;
    case "m_85950_":cur[5]=(float)xs[3];break;
    case "m_5601_":case "m_86008_":break;
    case "m_85969_":ensure(((int)xs[0])==0x00F000F0);break;
    case "m_5752_":for(double v:cur)ensure(Double.isFinite(v));verts.add(cur);return null;
    default:throw new AssertionError(m.getName());
   }return proxy;
  }
 }
 public static void main(String[] args)throws Exception{
  StringBuilder dump=new StringBuilder();
  var f=new Point(0,0,1);var r=new Point(-1,0,0);var b=new Point(-.22,-.16,.85);var zero=new Point(0,0,0);float[][] uv={{0,1,0,1},{0,1,0,1},{0,1,0,1},{0,1,0,1}};
  Ribbon ribbon=new Ribbon(null,b,f,r,17,23,false,uv),reduced=new Ribbon(null,b,f,r,17,58,true,uv);
  boolean drift=false,later=false;int maximum=0;
  for(int tick=0;tick<=67;tick++){
   if(tick>0){ribbon.m_5989_();reduced.m_5989_();}
   Sink capture=new Sink();ribbon.emit(capture.vc,zero,.1f);Sink rd=new Sink();reduced.emit(rd.vc,zero,.1f);
   int count=capture.verts.size();maximum=Math.max(maximum,count);ensure(count<=48&&count%8==0&&rd.verts.size()<=count);
   for(double[] v:capture.verts){ensure(v[2]>.20);ensure(v[3]>=0&&v[3]<=1&&v[4]>=0&&v[4]<=1);ensure(v[5]>0&&v[5]<=1);}
   if(tick==1||tick==6){double[] v=capture.verts.get(0);int col=(int)((v[3]*1296)/324),row=(int)((v[4]*400)/132);
    if(tick==1){ensure(col==0&&row==0);drift=true;}else{ensure(col==1&&row==1);later=true;ensure(rd.verts.size()<count);}}
   if(tick==66)ensure(count==0);if(tick==67)ensure(!ribbon.m_107276_());
  }
  ensure(drift&&later&&maximum==48);
  System.out.println("PASS: actual vanilla Particle + production render method at 68 sample times; two distinct temporal cells; correct atlas bounds, finite values, reduced particles, fade, expiry; max 48 vertices per effect. No game window.");
 }
}