package dev.kordon.p047;
import java.util.UUID;
/** Deterministic server-owned state machine. HUD/visuals can only observe it; transactions run on the game thread. */
public final class Machine {
 public enum Mode { NEEDLE,ECHO,ECLIPSE }
 public enum Phase { IDLE,DRAWING,CYCLING,RELOADING,SWITCHING_MODE,PREPARING,READY,RECOVERING,COOLING,INSPECTING }
 public enum Input { PRESS,RELEASE,ECHO_SECOND,MODE,RELOAD,MANUAL_COOL,INSPECT,BIPOD,CANCEL,BREATH_IN,BREATH_OUT,PANEL,MODE_PREV }
 public interface World {
   boolean shot(Mode mode,boolean second); // no cost on rejected game spawn
   int load(Mode mode,int count);          // actual number moved from player's inventory
   void pulse(String event);
   boolean support();
   default boolean breathe(boolean start,long n,Rules r){return false;}
 }
 public final UUID id;
 public int standard,rare,skin,unlocks=1,shots,hits,overheats,zoom,inspects,panel;
 public double longest;
 public boolean newItem=true,firstDrawing=false,bipod=false;
 public float heatBase; public long heatAt,forcedEnd,cooldownUntil;
 public Mode mode=Mode.NEEDLE,desired=Mode.NEEDLE;
 public Phase phase=Phase.IDLE;
 public long deadline,pressed=-1,burstAt,seq=-1;
 public boolean held,secondPending,secondDone;
 public Machine(UUID id){this.id=id;}
 public int magazine(){return mode==Mode.ECLIPSE?rare:standard;}
 public int cap(Rules r){return mode==Mode.ECLIPSE?r.rareCap:r.cap;}
 public int mask(){return 1<<mode.ordinal();}
 public float heat(long n,Rules r){if(!r.enableHeat)return 0;
   if(forcedEnd>0){long f=Math.max(0,forcedEnd-r.coolingTicks);
     if(n<forcedEnd)return Math.max(r.recoveryHeat,Math.min(100,heatBase-(heatBase-r.recoveryHeat)*Math.max(0,n-f)/Math.max(1f,r.coolingTicks)));
     return Math.max(0,r.recoveryHeat-(Math.max(0,n-forcedEnd-r.coolingDelay))*r.coolingRate);}
   return Math.max(0,heatBase-Math.max(0,n-heatAt-r.coolingDelay)*r.coolingRate);
 }
 private void cooling(long n,Rules r,World w,float current){heatBase=current; heatAt=n;forcedEnd=n+r.coolingTicks;phase=Phase.COOLING;deadline=forcedEnd;cooldownUntil=forcedEnd;held=false;pressed=-1;secondPending=false;w.pulse("cooling_start");}
 public void equip(long n,Rules r,World w){held=false;pressed=-1;secondPending=false;seq=-1;firstDrawing=newItem;if(r.enableHeat&&forcedEnd>n){phase=Phase.COOLING;deadline=forcedEnd;w.pulse("cooling_start");}else {phase=Phase.DRAWING;deadline=n+(newItem?48:17);w.pulse(newItem?"first_equip":"draw");newItem=false;} }
 public boolean cancel(World w){boolean dirty=phase!=Phase.IDLE||held||bipod;if(phase==Phase.PREPARING||phase==Phase.READY)w.pulse("cancel_eclipse"); if(phase==Phase.RELOADING)w.pulse("reload_interrupt"); if(phase==Phase.SWITCHING_MODE)desired=mode; held=false;pressed=-1;secondPending=false;secondDone=false;bipod=false;phase=Phase.IDLE;deadline=0;return dirty;}
 public boolean tick(long n,Rules r,World w,boolean unstable){
   boolean dirty=false;
   if(!r.enableHeat&&(phase==Phase.COOLING||forcedEnd!=0||heatBase!=0)){if(phase==Phase.COOLING){phase=Phase.IDLE;cooldownUntil=n;deadline=n;w.pulse("cooling_end");}forcedEnd=0;heatAt=n;heatBase=0;dirty=true;}
   if(unstable && (phase==Phase.PREPARING||phase==Phase.READY)){cancel(w);return true;}
   if(bipod && !w.support()){bipod=false;w.pulse("bipod_retract");dirty=true;}
   if(phase==Phase.COOLING && n>=deadline){heatBase=r.recoveryHeat;heatAt=forcedEnd;forcedEnd=0;phase=Phase.IDLE;w.pulse("cooling_end");return true;}
   if((phase==Phase.RECOVERING||phase==Phase.CYCLING||phase==Phase.DRAWING||phase==Phase.INSPECTING)&&n>=deadline){phase=Phase.IDLE;dirty=true;}
   if(phase==Phase.SWITCHING_MODE&&n>=deadline){mode=desired;phase=Phase.IDLE;if(mode==Mode.ECLIPSE&&r.enableBipod&&w.support()){bipod=true;w.pulse("bipod_deploy");}w.pulse("mode_ready");return true;}
   if(phase==Phase.RELOADING&&n>=deadline){int need=Math.max(0,cap(r)-magazine());int given=Math.min(need,Math.max(0,w.load(mode,need)));if(mode==Mode.ECLIPSE)rare+=given;else standard+=given;phase=Phase.IDLE;w.pulse(given>0?"magazine_click":"no_ammo");return true;}
   if(phase==Phase.PREPARING&&n>=deadline){phase=Phase.READY;deadline+=r.holdTicks;w.pulse("ready_eclipse");dirty=true;}
   if(phase==Phase.READY&&n>=deadline){cancel(w);dirty=true;}
   if(mode==Mode.ECHO&&held&&secondPending&&!secondDone&&n>=burstAt+r.echoGap&&n<burstAt+r.echoCD){secondPending=false;secondDone=true;dirty|=fire(n,r,w,true);}
   return dirty;
 }
 public boolean input(Input cmd,long serial,long n,Rules r,World w){
   if(serial<=seq || serial<0)return false;seq=serial;
   if(cmd==Input.CANCEL){w.breathe(false,n,r);return cancel(w);}
   if(cmd==Input.BREATH_IN||cmd==Input.BREATH_OUT)return w.breathe(cmd==Input.BREATH_IN,n,r);
   if(cmd==Input.RELEASE){boolean wasHeld=held;held=false;secondPending=false;if(!wasHeld)return false;
     if(mode==Mode.ECLIPSE&&(phase==Phase.READY||phase==Phase.PREPARING)){if(n-pressed>=r.readyTicks&&n-pressed<r.readyTicks+r.holdTicks)return fire(n,r,w,false);return cancel(w);}
     if(mode==Mode.ECHO&&!secondDone&&standard>0)w.pulse("cancel_echo");return true;}
   if(cmd==Input.ECHO_SECOND){if(mode!=Mode.ECHO||!held||secondDone||n>=burstAt+r.echoCD||standard<=0)return false;secondPending=true;
     if(n<burstAt+r.echoGap)return false;secondPending=false;secondDone=true;return fire(n,r,w,true);}
   if(cmd==Input.RELOAD && phase==Phase.RELOADING){cancel(w);return true;}
   if((cmd==Input.MODE||cmd==Input.MODE_PREV) && (phase==Phase.PREPARING||phase==Phase.READY||phase==Phase.INSPECTING))cancel(w);
   if(phase!=Phase.IDLE||n<cooldownUntil)return false;
   switch(cmd){
    case PANEL->{panel=(panel+1)%3;w.pulse("panel_page");return true;}
    case MODE,MODE_PREV->{Mode next=mode;int dir=cmd==Input.MODE?1:-1;for(int i=1;i<=3;i++){Mode test=Mode.values()[Math.floorMod(mode.ordinal()+dir*i,3)];if((unlocks&(1<<test.ordinal()))!=0&&(test!=Mode.ECHO||r.enableEcho)&&(test!=Mode.ECLIPSE||r.enableEclipse)){next=test;break;}} if(next==mode){w.pulse("mode_locked");return false;}desired=next;phase=Phase.SWITCHING_MODE;deadline=n+(mode==Mode.ECLIPSE||next==Mode.ECLIPSE?r.switchEclipse:r.switchEcho);w.pulse("mode_"+mode.name().toLowerCase(java.util.Locale.ROOT)+"_to_"+next.name().toLowerCase(java.util.Locale.ROOT));return true;}
    case RELOAD->{if(magazine()>=cap(r)){w.pulse("check_magazine");return false;}phase=Phase.RELOADING;deadline=n+(mode==Mode.ECLIPSE?r.reloadRare:magazine()>0?r.reloadT:r.reloadE);w.pulse(mode==Mode.ECLIPSE?"reload_eclipse":magazine()>0?"reload_tactical":"reload_empty");return true;}
    case MANUAL_COOL->{float h=heat(n,r);if(!r.enableHeat||h<=r.recoveryHeat)return false;cooling(n,r,w,h);return true;}
    case BIPOD->{if(!r.enableBipod)return false;if(!bipod&&!w.support()){w.pulse("support_missing");return false;}bipod=!bipod;w.pulse(bipod?"bipod_deploy":"bipod_retract");return true;}
    case INSPECT->{phase=Phase.INSPECTING;int i=Math.floorMod(inspects++,skin==4?4:3);deadline=n+new int[]{120,140,160,180}[i];w.pulse(new String[]{"inspect_standard","inspect_diagnostic","inspect_service","inspect_rare"}[i]);return true;}
    case PRESS->{if((mode==Mode.ECHO&&!r.enableEcho)||(mode==Mode.ECLIPSE&&!r.enableEclipse)||(unlocks&mask())==0){w.pulse("mode_locked");return false;}if(held)return false;held=true;pressed=n;secondDone=false;secondPending=false;if(magazine()<=0){w.pulse("empty_trigger");return true;}if(mode==Mode.ECLIPSE){phase=Phase.PREPARING;deadline=n+r.readyTicks;w.pulse("prepare_eclipse");return true;}burstAt=n;return fire(n,r,w,false);}
    default->{return false;}
   }
 }
 private boolean fire(long n,Rules r,World w,boolean second){
   if(magazine()<=0){w.pulse("empty_trigger");return false;}
   if(!w.shot(mode,second)){cancel(w);w.pulse("not_ready");return false;}
   if(mode==Mode.ECLIPSE)rare--;else standard--;
   if(shots<Integer.MAX_VALUE)shots++;
   float h=r.enableHeat?Math.min(100,heat(n,r)+switch(mode){case NEEDLE->r.heatN;case ECHO->r.heatE;case ECLIPSE->r.heatX;}):0;heatBase=h;heatAt=n;forcedEnd=0;
   w.pulse(mode==Mode.NEEDLE?"fire_needle":mode==Mode.ECLIPSE?"fire_eclipse":second?"fire_echo_second":"fire_echo_first");
   if(r.enableHeat&&h>=r.thermalLock){if(overheats<Integer.MAX_VALUE)overheats++;cooling(n,r,w,h);}
   else {cooldownUntil=mode==Mode.ECHO?burstAt+r.echoCD:n+(mode==Mode.NEEDLE?r.needleCD:r.eclipseCD);phase=mode==Mode.NEEDLE?Phase.CYCLING:Phase.RECOVERING;deadline=cooldownUntil;}return true;
 }
}
