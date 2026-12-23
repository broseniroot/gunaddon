package dev.kordon.p047;
/** Values are Minecraft health points and game ticks. Never derive physical parameters from these game rules. */
public final class Rules {
 public int cap=5, rareCap=3, needleCD=25, echoGap=12, echoCD=36, readyTicks=36, holdTicks=80, eclipseCD=64, switchEcho=13, switchEclipse=26, reloadT=56,reloadE=82,reloadRare=96, coolingTicks=90, coolingDelay=30, heatN=10,heatE=14,heatX=75, recoveryHeat=30,breathMax=100,breathRest=140, thermalLock=100, budget=3,fatigueStart=60,fatigueMax=240;
 public float coolingRate=.4f, needleHP=17, echoHP=12,eclipseHP=60, pvpMax=24, pvpThrough=14, bossCap=32,goalNeedle=.45f,goalEcho=.35f,goalEclipse=.75f,movePrep=.30f,spreadStanding=.50f,spreadMoving=1.45f,spreadCrouch=.26f,spreadProne=.14f,spreadSupport=.07f,headNeedle=1.6f,headEcho=1.25f,fatigueGain=.6f;
 public boolean enableEcho=true, enableEclipse=true, allowConfirmedUnclaimed=false, enableBipod=true,enableBreath=true,enableFatigue=true,enableHeat=true;
}
