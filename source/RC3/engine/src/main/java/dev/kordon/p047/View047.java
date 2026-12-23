package dev.kordon.p047;
import java.util.Locale;
/** Pure Minecraft display projections, unitless HUD values. No render pass, entity or chunk lookup. */
public final class View047{
 public static final int STATUS=0,STATISTICS=1,SERIAL=2;
 private static final String[] sk={"OBJ 047","WHITE","DARK","RUST","SOLAR"};
 public static float light(float nativeBrightness,float strength){
  if(!Float.isFinite(nativeBrightness)||!Float.isFinite(strength)||strength<=0||nativeBrightness<=0||nativeBrightness>=1)return nativeBrightness;
  float a=Math.min(1,strength)*2.1f;return nativeBrightness*(1+a)/(1+a*nativeBrightness);
 }
 public static float fatigue(int ticks,boolean supported,boolean prone,boolean crouched,boolean breath,Rules r){
  if(!r.enableFatigue||supported||breath)return 0;
  float q=Math.min(1,Math.max(0,ticks-r.fatigueStart)/(float)Math.max(1,r.fatigueMax-r.fatigueStart));
  return q*(prone?.10f:crouched?.43f:1f)*r.fatigueGain;
 }
 public static int minutes(int ticks, boolean aim){return aim?Math.min(24000,ticks+1):Math.max(0,ticks-4);}
 public static int echoLights(int ammo,Machine.Phase phase,boolean held,boolean second){if(ammo<=0)return 0;if(phase==Machine.Phase.RECOVERING)return held&&!second?2:0;
  if(phase!=Machine.Phase.IDLE)return 0;return ammo==1?1:3;}
 public static float temperature(float base,long at,long end,long now,Rules r){
  if(!r.enableHeat)return 0;if(!Float.isFinite(base))return 0;float h=Math.max(0,Math.min(100,base));
  if(end>now)return (float)(r.recoveryHeat+(h-r.recoveryHeat)*Math.min(1,(end-now)/(double)Math.max(1,r.coolingTicks)));
  if(end>0){h=r.recoveryHeat;at=end;}
  return Math.max(0,h-Math.max(0,now-at-r.coolingDelay)*r.coolingRate);
 }
 static String two(int v){return v<10?"0"+v:Integer.toString(v);}
 static String three(int v){return v<10?"00"+v:v<100?"0"+v:Integer.toString(v);}
 public static String[] panel(int page,Machine.Mode mode,Machine.Phase phase,int ammo,int capacity,int heat,String serial,int skin,int shots,int hits,int overheats,double longest,int lastInspect,boolean first,long remaining,String notice){
  if(first&&phase==Machine.Phase.DRAWING&&remaining>9)return new String[]{"MERIDIAN 047",remaining>31?"DISPLAY START":"CHECK   047",remaining>18?"STANDBY":"OPTICS OK"};
  int which=page;if(phase==Machine.Phase.INSPECTING&&lastInspect==1)which=STATISTICS;if(phase==Machine.Phase.INSPECTING&&lastInspect==3)which=SERIAL;
  if(which==STATISTICS)return new String[]{"047   STATS","S "+Math.min(9999,shots)+" H "+Math.min(9999,hits),"OH "+Math.min(99,overheats)+"  "+Math.min(999,Math.round(longest))+"b"};
  String sn=serial==null?"":serial.replace("047-","").toUpperCase(Locale.ROOT);if(sn.length()>8)sn=sn.substring(0,8);
  if(which==SERIAL)return new String[]{"MERIDIAN 047",sn.isEmpty()?"PROTOTYPE":sn,sk[Math.min(sk.length-1,Math.max(0,skin))]};
  String state=notice==null||notice.isEmpty()?switch(phase){case COOLING->"COOLING";case PREPARING,INSPECTING->"CHECK";case RELOADING->"RELOAD";case DRAWING,SWITCHING_MODE,CYCLING,RECOVERING->"STANDBY";case READY->"READY";default->ammo<=0?"EMPTY":heat>=90?"HOT":"READY";}:notice;
  return new String[]{"KSV-12   047",mode.name()+" "+two(ammo)+"/"+two(capacity),"T"+three(heat)+" "+state};
 }
 private View047(){}
}
