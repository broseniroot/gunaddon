package org.meridian.eclipsefx;
import java.lang.reflect.*;import dev.kordon.p047.Machine;import net.minecraft.server.level.ServerLevel;import net.minecraft.world.phys.Vec3;import net.minecraft.world.level.block.state.BlockState;import net.minecraft.core.particles.BlockParticleOption;
/** Executes the built decoration against recording fixtures, not Minecraft. */
public class CheckSurface {
  static final class S extends SurfaceFilm{}
  static void set(Object o,String n,Object v)throws Exception{Field f=SurfaceFilm.class.getDeclaredField(n);f.setAccessible(true);f.set(o,v);}
  public static void main(String[] args)throws Exception{
    Method m=java.util.Arrays.stream(SurfaceFilm.class.getDeclaredMethods()).filter(x->x.getName().endsWith("$surface")).findFirst().orElseThrow();m.setAccessible(true);
    for(var mode:Machine.Mode.values()){var f=new S();var w=new ServerLevel();var material=new BlockState();set(f,"mode",mode);set(f,"world047",w);
     for(int i=0;i<7;i++)m.invoke(f,new Vec3(2,4,5),material,null,null);
     int expect=mode==Machine.Mode.ECLIPSE?13:0;if(w.emitted.size()!=expect)throw new AssertionError(mode);
     long count=w.emitted.stream().filter(o->(o instanceof BlockParticleOption a)&&a.state==material).count();
     if(count!=(expect==0?0:8))throw new AssertionError("material not preserved");System.out.println("PASS fixture "+mode+" particles="+expect+" material="+count);
    }
  }
}
