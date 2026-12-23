"""Build against user-provided production Forge SRG + Kordon classpath, or OFFLINE ABI fixtures for isolated interaction tests.
Only the two production classes and metadata are included in the companion, never fixtures/Forge/Minecraft/Kordon classes.
"""
from pathlib import Path
import io,sys,os,zipfile,subprocess,tempfile,hashlib,json
P=Path(__file__).resolve().parent
def ann(pkg,n,fields):return 'package '+pkg+';import java.lang.annotation.*;@Retention(RetentionPolicy.RUNTIME) public @interface '+n+' {'+fields+'}'
F={}
def cls(n,s):F[n.replace('.','/')+'.java']='package '+n.rsplit('.',1)[0]+';'+s
for n,fs in [('Mixin','String[] targets() default {};boolean remap() default true;'),('Final',''),('Shadow',''),('Unique','')]:
 pkg='org.spongepowered.asm.mixin';F[(pkg+'.'+n).replace('.','/')+'.java']=ann(pkg,n,fs)
pkg='org.spongepowered.asm.mixin.injection'
for n,fs in [('At','String value();'),('Inject','String[] method();At[] at();boolean remap() default true;int require() default -1;int allow() default -1;')]:
 F[(pkg+'.'+n).replace('.','/')+'.java']=ann(pkg,n,fs)
F['net/minecraftforge/fml/common/Mod.java']=ann('net.minecraftforge.fml.common','Mod','String value();')
cls('org.spongepowered.asm.mixin.injection.callback.CallbackInfo','public class CallbackInfo{}')
cls('dev.kordon.p047.Machine','public class Machine{public enum Mode { NEEDLE,ECHO,ECLIPSE }}')
cls('net.minecraft.world.phys.Vec3','public class Vec3{public final double f_82479_,f_82480_,f_82481_;public Vec3(double a,double b,double c){f_82479_=a;f_82480_=b;f_82481_=c;}}')
cls('net.minecraft.world.level.block.state.BlockState','public class BlockState{}')
cls('net.minecraft.resources.ResourceLocation','public class ResourceLocation{}')
cls('org.joml.Vector3f','public class Vector3f{public Vector3f(float x,float y,float z){}}')
pkg='net.minecraft.core.particles.'
cls(pkg+'ParticleOptions','public interface ParticleOptions{}')
cls(pkg+'ParticleType','public class ParticleType<T extends ParticleOptions>{}')
cls(pkg+'ParticleTypes','public class ParticleTypes{public static final ParticleType<BlockParticleOption> f_123794_=new ParticleType<>();}')
cls(pkg+'BlockParticleOption','public class BlockParticleOption implements ParticleOptions{public Object state;public BlockParticleOption(ParticleType<BlockParticleOption> type,net.minecraft.world.level.block.state.BlockState s){state=s;}}')
cls(pkg+'DustParticleOptions','public class DustParticleOptions implements ParticleOptions{public DustParticleOptions(org.joml.Vector3f rgb,float scale){}}')
cls('net.minecraft.server.level.ServerLevel','public class ServerLevel{public final java.util.ArrayList<net.minecraft.core.particles.ParticleOptions> emitted=new java.util.ArrayList<>();public int m_8767_(net.minecraft.core.particles.ParticleOptions o,double x,double y,double z,int count,double dx,double dy,double dz,double speed){for(int i=0;i<count;i++)emitted.add(o);return 0;}}')
def run(*args):subprocess.run(args,check=True)
def java_compile(srcs,dest,classpath=None):
 dest.mkdir(parents=True,exist_ok=True)
 cmd=['java','-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-source','17','-target','17','-Xlint:-options','-g:none','-d',str(dest)]
 if classpath:cmd+=['-classpath',str(classpath)]
 run(*(cmd+list(map(str,srcs))))
def build():
 import argparse
 arg=argparse.ArgumentParser();arg.add_argument('--classpath',help='real 1.20.1 Forge production SRG + Kordon + Mixin + JOML, separated by os.pathsep');a=arg.parse_args()
 with tempfile.TemporaryDirectory(dir=P) as t:
  d=Path(t);fixtures=d/'fixtures';fout=d/'test-classes';actual=d/'compiled'
  for k,v in F.items():
   f=fixtures/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(v)
  java_compile(fixtures.rglob('*.java'),fout)
  mix=os.environ.get("FX13_MIXIN_JAR");
  if not a.classpath and (not mix or not Path(mix).is_file()):raise SystemExit("Supply a real FX13_MIXIN_JAR or --classpath; fixture annotation retention must not enter production.")
  prod=a.classpath or (mix+os.pathsep+str(fout));java_compile((P/'java').rglob('*.java'),actual,prod)
  java_compile([P/'CheckSurface.java'],fout,str(actual)+os.pathsep+str(fout))
  run('java','-cp',str(actual)+os.pathsep+str(fout),'org.meridian.eclipsefx.CheckSurface')
  files={p.relative_to(P/'res').as_posix():p.read_bytes() for p in (P/'res').rglob('*') if p.is_file()}
  files.update({p.relative_to(actual).as_posix():p.read_bytes() for p in actual.rglob('*.class')})
  assert len([k for k in files if k.endswith('.class')])==2 and all(int.from_bytes(b[6:8],'big')==61 for k,b in files.items() if k.endswith('.class'))
  with zipfile.ZipFile(P/'Kordon-Eclipse-Surface-13.jar','w') as z:
   for k,v in sorted(files.items()):i=zipfile.ZipInfo(k,(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
if __name__=='__main__':build()
