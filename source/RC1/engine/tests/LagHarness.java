import dev.kordon.p047.*;
import java.io.*;import java.net.*;import java.util.*;import java.util.concurrent.*;
/** Timing harness ONLY. Real loopback TCP, synthetic instrumented round-trip delay; not a connected Forge client. */
public final class LagHarness {
 static final class World implements Machine.World {
   int count;public boolean shot(Machine.Mode m,boolean second){count++;return true;}
   public int load(Machine.Mode m,int count){return 0;}public void pulse(String s){}public boolean support(){return true;}
 }
 public static void main(String[] args) throws Exception {
  for(int delay:new int[]{200,350,800})run(delay);
 }
 static void run(int rtt)throws Exception{
  var world=new World();var r=new Rules();var m=new Machine(UUID.randomUUID());m.mode=Machine.Mode.ECHO;m.desired=m.mode;m.unlocks=7;m.standard=5;
  final var pool=Executors.newSingleThreadScheduledExecutor();
  try(var listener=new ServerSocket(0,8,InetAddress.getLoopbackAddress());var client=new Socket(InetAddress.getLoopbackAddress(),listener.getLocalPort());var server=listener.accept()){
   client.setTcpNoDelay(true);server.setTcpNoDelay(true);client.setSoTimeout(6500);server.setSoTimeout(6500);
   var output=new DataOutputStream(client.getOutputStream());var in=new DataInputStream(server.getInputStream());var ack=new DataOutputStream(server.getOutputStream());var got=new DataInputStream(client.getInputStream());
   // STOP is an app-level marker; packets are TCP-framed. Schedules preserve physical order even when latency is large.
   int[][]events={{0,0,1},{55,1,2},{70,1,2},{1950,0,3},{2600,2,4},{2620,2,4},{2700,1,5},{2740,-1,6}};
   long zero=System.nanoTime();
   List<ScheduledFuture<?>> scheduled=new ArrayList<>();
   for(int[]e:events)scheduled.add(pool.schedule(()->{try{output.writeInt(e[1]);output.writeInt(e[2]);output.flush();}catch(IOException x){throw new UncheckedIOException(x);}},rtt/2+e[0],TimeUnit.MILLISECONDS));
   for(;;){int op=in.readInt(),seq=in.readInt();long n=(System.nanoTime()-zero)/50_000_000L+30;m.tick(n,r,world,false);if(op<0)break;m.input(Machine.Input.values()[op],seq,n,r,world);}
   Thread.sleep(rtt-rtt/2);ack.writeInt(world.count);ack.writeInt(m.standard);ack.flush();
   int count=got.readInt(),bank=got.readInt();if(count!=3||bank!=2)throw new AssertionError("rtt="+rtt+" n="+count+" bank="+bank);
   System.out.println("PASS loopback RTT profile="+rtt+"ms actual TCP; fast user release 1, held series 2, duplicate messages 0 extra; bank="+bank+". No Forge client.");for(var x:scheduled)x.get();
  }finally{pool.shutdownNow();}
 }
}
