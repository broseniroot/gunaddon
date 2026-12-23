package dev.kordon.p047;
import net.minecraftforge.common.ForgeConfigSpec;
import java.util.*;import java.util.function.*;
public final class Settings{
 static final Rules R=new Rules();
 public static final ForgeConfigSpec SERVER,CLIENT,COMMON;
 static final List<Runnable> serverReads=new ArrayList<>();
 static final ForgeConfigSpec.BooleanValue hud,sway,sound,flash,particles,breath,display,night,ambience;
 static final ForgeConfigSpec.DoubleValue brightness,kick,volume,particleScale,nightStrength,actionVolume,worldVolume;
 static final ForgeConfigSpec.ConfigValue<List<? extends String>> materialList;
 static final Map<String,Integer> MATERIALS=new HashMap<>();
 static final ForgeConfigSpec.BooleanValue debug;
 static final Set<String> NO_PASS=Set.of("minecraft:bedrock","minecraft:obsidian","minecraft:crying_obsidian","minecraft:iron_block","minecraft:barrier","minecraft:structure_void","minecraft:reinforced_deepslate");
 static{
  var b=new ForgeConfigSpec.Builder();
  for(var f:Rules.class.getFields())try{
    String key=f.getName();if(f.getType()==int.class){
      int old=f.getInt(R);int min=Set.of("coolingDelay","budget","heatN","heatE","heatX").contains(key)?0:1;
      int max=key.equals("budget")?3:key.equals("cap")||key.equals("rareCap")?64:key.equals("thermalLock")?100:key.equals("recoveryHeat")?85:1200;
      var v=b.defineInRange(key,old,min,max);serverReads.add(()->{try{f.setInt(R,v.get());}catch(IllegalAccessException e){throw new IllegalStateException(e);}});
    }else if(f.getType()==float.class){var v=b.defineInRange(key,(double)f.getFloat(R),.01,key.equals("movePrep")?1:key.startsWith("goal")?4:key.startsWith("spread")?5:key.startsWith("head")?3:key.equals("coolingRate")?10:key.equals("fatigueGain")?1:200);
     serverReads.add(()->{try{f.setFloat(R,v.get().floatValue());}catch(IllegalAccessException e){throw new IllegalStateException(e);}});
    }else {var v=b.define(key,f.getBoolean(R));serverReads.add(()->{try{f.setBoolean(R,v.get());}catch(IllegalAccessException e){throw new IllegalStateException(e);}});}
  }catch(IllegalAccessException e){throw new ExceptionInInitializerError(e);}
  materialList=b.comment("Только перечисленные ванильные блоки; формат minecraft:id=1..3. Контейнеры, железо, защита и неизвестные ID не пропускают.").defineListAllowEmpty(List.of("materialWhitelist"),Settings::defaults,o->o instanceof String s&&s.matches("minecraft:[a-z0-9_/.-]+=[123]"));
  SERVER=b.build();b=new ForgeConfigSpec.Builder();hud=b.define("hud",true);sway=b.define("cameraSway",true);sound=b.define("sounds",true);flash=b.define("muzzleFlash",true);particles=b.define("particles",true);breath=b.define("breathing",true);display=b.define("diagnostic",true);brightness=b.defineInRange("hudOpacity",.92,.15,1);kick=b.defineInRange("cameraKick",.65,0,1);volume=b.defineInRange("volume",.74,0,1);particleScale=b.defineInRange("particleScale",.65,0,1);night=b.comment("Лёгкий контраст родного освещения только в тёмной области при активной оптике 047; без подсветки существ.").define("nightContrast",false);nightStrength=b.defineInRange("nightContrastStrength",.52,0,1);ambience=b.define("worldFoley",true);worldVolume=b.defineInRange("worldFoleyVolume",.74,0,1);actionVolume=b.defineInRange("mechanismVolume",.82,0,1);CLIENT=b.build();b=new ForgeConfigSpec.Builder();debug=b.comment("Отладочные сообщения о загрузке конфигурации (без данных игроков)").define("logConfiguration",false);COMMON=b.build();
 }
 public static List<String> defaults(){
  var l=new ArrayList<>(List.of("minecraft:glass=1","minecraft:glass_pane=1","minecraft:dirt=1","minecraft:coarse_dirt=1","minecraft:sand=1","minecraft:red_sand=1","minecraft:bricks=2","minecraft:stone=2"));
  for(String x:"oak spruce birch jungle acacia dark_oak mangrove cherry azalea flowering_azalea".split(" "))l.add("minecraft:"+x+"_leaves=1");
  for(String x:"oak spruce birch jungle acacia dark_oak mangrove cherry bamboo crimson warped".split(" "))l.add("minecraft:"+x+"_planks=1");
  for(String x:"white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black".split(" "))for(String mat:List.of("wool=1","stained_glass=1","stained_glass_pane=1","concrete=3"))l.add("minecraft:"+x+"_"+mat);return l;
 }
 public static void reload(){for(var r:serverReads)r.run();R.recoveryHeat=Math.min(R.recoveryHeat,R.thermalLock-1);R.fatigueMax=Math.max(R.fatigueStart+1,R.fatigueMax);R.echoCD=Math.max(R.echoGap+1,R.echoCD);MATERIALS.clear();for(String e:materialList.get()){String[] a=e.split("=");if(a.length==2&&!NO_PASS.contains(a[0]))MATERIALS.put(a[0],Integer.parseInt(a[1]));}}
}
