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
  int[] expectedTicks={1,6,15,40,55,66,67};int[] counts={24,32,24,24,8,0,0};
  for(int tick=0;tick<=67;tick++){
   if(tick>0){ribbon.m_5989_();reduced.m_5989_();}
   int idx=-1;for(int i=0;i<expectedTicks.length;i++)if(tick==expectedTicks[i])idx=i;
   if(idx<0)continue;
   Sink capture=new Sink();ribbon.emit(capture.vc,zero,.1f);
   if(capture.verts.size()!=counts[idx])throw new AssertionError("tick "+tick+" actual "+capture.verts.size()+" expected "+counts[idx]);
   for(double[] v:capture.verts){ensure(v[2]>.20);ensure(v[3]>=0&&v[3]<=1&&v[4]>=0&&v[4]<=1);ensure(v[5]>0&&v[5]<=1);}
   if(tick==6){Sink rd=new Sink();reduced.emit(rd.vc,zero,.1f);ensure(rd.verts.size()==24);}
   if(args.length==1){int k=0;for(int layer=0;layer<4;layer++){if(opacity((tick+.1)/20.,layer)<.008f)continue;for(int j=0;j<8;j++) {double[] v=capture.verts.get(k++);dump.append(tick).append(',').append(NAMES[layer]);for(double n:v)dump.append(',').append(n);dump.append('\n');}}}
   if(tick==67)ensure(!ribbon.m_107276_());System.out.println("tick "+tick+": submitted vertices "+capture.verts.size());
  }
  if(args.length==1)java.nio.file.Files.writeString(java.nio.file.Path.of(args[0]),dump.toString());
  System.out.println("PASS: production quad generator, fade order, finite coordinates, translucent UVs, reduced setting and expiry on actual 1.20.1 Particle base. No client window.");
 }
}
