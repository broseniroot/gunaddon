package dev.kordon.precision;
public class ScopeStateTest {
 static void ok(boolean yes,String what){if(!yes)throw new AssertionError(what);System.out.println("PASS "+what);}
 static ScopeState after(int ticks,boolean moving,boolean prone,boolean supported,boolean holding,boolean fatigue,boolean breath){
    ScopeState s=new ScopeState();for(int i=0;i<ticks;i++)s.tick(moving,prone,supported,holding,fatigue,breath);return s;
 }
 public static void main(String[] args){
  ScopeState standing=after(200,false,false,false,false,true,true), onGround=after(200,false,true,true,false,true,true),walking=after(200,true,false,false,false,true,true);
  ok(walking.amplitude()>standing.amplitude() && standing.amplitude()>onGround.amplitude(),"movement and ground support order");
  ScopeState fresh=after(60,false,false,false,false,true,true);ok(standing.amplitude()>fresh.amplitude(),"prolonged standing fatigue");
  ScopeState held=after(28,false,false,false,true,true,true);ok(held.energy()==44 && held.status().equals("HOLD"),"limited breath drains, no infinite hold");
  ok(held.amplitude()<fresh.amplitude(),"holding breath temporarily steadies camera");
  for(int i=0;i<80;i++)held.tick(false,false,false,true,true,true);ok(held.energy()==0 && held.status().equals("REC"),"held key cannot regenerate and re-trigger");
  for(int i=0;i<30;i++)held.tick(false,false,false,false,true,true);ok(held.energy()>=24,"release recovers energy");
  held.tick(false,false,false,true,true,true);ok(held.status().equals("HOLD"),"hold available after recovery");
  ScopeState ignore=after(300,false,false,false,true,false,false);ok(ignore.energy()==100 && ignore.amplitude()<.09,"disabled breath and fatigue");
  ScopeState resting=after(70,true,false,false,false,true,true);resting.rest();ok(resting.yaw()==0f && resting.pitch()==0f && resting.amplitude()==0f,"ADS exit removes offsets");
  ScopeState noMove=after(14,true,true,false,true,true,true);ok(noMove.energy()==100 && noMove.status().equals("LOW"),"breath cannot activate while moving");
  held.clear();ok(held.energy()==100 && held.status().equals("SEVER"),"new player/weapon resets state");
 }
}
