package dev.kordon.precision;
/** Client-only feel, in game ticks and arbitrary camera units. No targeting, lead assistance or world scanning. */
public final class ScopeState {
    private int aimTicks, phase;
    private float energy=100, sway, yaw, pitch;
    private boolean spent;
    private String status="SEVER";
    public void tick(boolean moving, boolean prone, boolean supported, boolean key, boolean fatigueOn, boolean breathOn) {
        aimTicks = Math.min(600,aimTicks+1);
        phase=(phase+1)%100000;
        boolean actual = breathOn && key && !moving && !spent && energy>0;
        if(actual) {
            energy=Math.max(0,energy-2.0f);
            if(energy==0) spent=true;
        } else {
            if(!key || !breathOn) energy=Math.min(100,energy+0.9f);
            if((!key || !breathOn) && energy>=24) spent=false;
        }
        float tired=fatigueOn ? Math.max(0,Math.min(1,(aimTicks-70)/180f)) : 0f;
        float target=(0.085f+tired*0.14f)*(moving?2.20f:supported?.26f:prone?.56f:1f)*(actual?.19f:1f);
        sway += (target-sway)*.18f;
        yaw=(float)((Math.sin(phase*.050)+.21*Math.sin(phase*.093))*.69*sway);
        pitch=(float)((Math.sin(phase*.072)+.16*Math.sin(phase*.036))*sway);
        status=actual?"HOLD":spent?"REC":supported?"REST":prone?"LOW":moving?"MOVE":"SEVER";
    }
    public void rest(){ aimTicks=0; yaw=0; pitch=0; sway=0; energy=Math.min(100,energy+1.25f); if(energy>=24)spent=false; status="SEVER"; }
    public void clear(){energy=100;spent=false;phase=0;rest();}
    public float yaw(){return yaw;} public float pitch(){return pitch;}
    public float amplitude(){return sway;} public int energy(){return Math.round(energy);}
    public String status(){return status;}
}
