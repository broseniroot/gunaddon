"""FX15 graphics-only delta against published FX14 source. No gameplay hooks added or altered."""
from pathlib import Path
import shutil,sys
p=Path(__file__).resolve().parent
base=Path(sys.argv[1]);shutil.copytree(base/'java',p/'java',dirs_exist_ok=True);shutil.copytree(base/'meta',p/'meta',dirs_exist_ok=True);shutil.copy2(base/'build.py',p/'build.py')
s=p/'java/org/meridian/ribbon14/Ribbon.java';v=s.read_text()
start=v.index('   float[] tile=uv[i];Point n=near;');end=v.index('\n  }',start)
v=v[:start]+'''   Point n=near;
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
   }'''+v[end:]
v=v.replace('float[] tile,float alpha){\n  float v0=tile[2],v1=tile[3];','float v0,float v1,float alpha){');s.write_text(v)
s=p/'java/org/meridian/ribbon14/LayerClock.java';v=s.read_text().replace('0,.035,.14,.63','0,.028,.10,.69').replace('0,.045,1.12,2.42','0,.03,.77,3.25').replace('0,.037,1.49,3.32','0,.026,1.39,3.4').replace('.055,.49,1.32,2.43','.027,.30,1.32,2.55');s.write_text(v)
s=p/'meta/META-INF/mods.toml';s.write_text(s.read_text().replace('0.14.0','0.15.0').replace('Polaris: Eclipse Ribbon','Polaris: Eclipse Ribbon FX15'))
s=p/'CheckRender.java';v=(base/'CheckRender.java').read_text();v=v[:v.index('  int[] expectedTicks=')]+'''  boolean drift=false,later=false;int maximum=0;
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
}''';s.write_text(v)
