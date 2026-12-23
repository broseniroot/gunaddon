package dev.kordon.p047;
import java.util.*;import com.tacz.guns.api.item.IGun;import com.tacz.guns.api.item.attachment.AttachmentType;import net.minecraft.resources.ResourceLocation;import net.minecraft.nbt.CompoundTag;import net.minecraft.world.item.ItemStack;
public final class ItemState {
 public static final ResourceLocation GUN=Mod047.key("polaris"),STD=Mod047.key("k12_standard"),RARE=Mod047.key("k12_eclipse");
 public static final String[] SKINS={"","_white","_dark","_rust","_solar"};public static final String DATA="kp047";
 public static boolean is(ItemStack s){var t=s.getTag();return t!=null&&GUN.toString().equals(t.getString("GunId"))&&IGun.getIGunOrNull(s)!=null;}
 public static UUID id(ItemStack s){var t=s.getTag();if(t==null)return null;var n=t.getCompound(DATA);return n.hasUUID("Instance")?n.getUUID("Instance"):null;}
 public static Machine read(ItemStack s,long now){
   var n=s.getOrCreateTag().getCompound(DATA);boolean known=n.hasUUID("Instance");var m=new Machine(known?n.getUUID("Instance"):UUID.randomUUID());var g=IGun.getIGunOrNull(s);
   m.standard=clamp(known?n.getInt("Standard"):(g==null?0:g.getCurrentAmmoCount(s)+(g.hasBulletInBarrel(s)?1:0)),0,Settings.R.cap);m.rare=clamp(n.getInt("Special"),0,Settings.R.rareCap);m.mode=Machine.Mode.values()[clamp(n.getInt("Mode"),0,2)];m.desired=m.mode;m.skin=clamp(n.getInt("Skin"),0,4);m.unlocks=(n.getInt("Unlocks")|s.getOrCreateTag().getInt("kp047Unlocks")|1)&15;m.zoom=clamp(n.getInt("Zoom"),0,4);
   m.panel=clamp(n.getInt("Panel"),0,2);m.newItem=!known||!n.getBoolean("Equipped");m.heatBase=finite(n.getFloat("Heat"));m.heatAt=clampTime(n.getLong("HeatAt"),now,0);m.cooldownUntil=clampTime(n.getLong("CooldownUntil"),now,1200);m.forcedEnd=clampTime(n.getLong("CoolEnd"),now,1200);m.shots=Math.max(0,n.getInt("Shots"));m.hits=Math.max(0,n.getInt("Hits"));m.overheats=Math.max(0,n.getInt("Overheats"));m.inspects=Math.max(0,n.getInt("Inspects"));m.longest=Math.max(0,Math.min(1024,n.getDouble("Longest")));return m;
 }
 static float finite(float n){return Float.isFinite(n)?Math.max(0,Math.min(100,n)):0;}static long clampTime(long v,long now,int future){return Math.max(0,Math.min(v,now+future));}
 static int clamp(int i,int lo,int hi){return Math.max(lo,Math.min(hi,i));}
 static String stem(Machine m){return (m.mode==Machine.Mode.NEEDLE?"":m.mode==Machine.Mode.ECHO?"_echo":"_eclipse")+SKINS[m.skin];}
 public static void save(ItemStack s,Machine m,long epoch) {
  var n=s.getOrCreateTagElement(DATA);n.putUUID("Instance",m.id);n.putString("Serial","047-"+m.id.toString().substring(0,8).toUpperCase(Locale.ROOT));n.putInt("Standard",m.standard);n.putInt("Special",m.rare);n.putInt("Mode",m.mode.ordinal());n.putInt("Skin",m.skin);n.putInt("Unlocks",m.unlocks);n.putInt("Zoom",m.zoom);n.putInt("Shots",m.shots);n.putInt("Hits",m.hits);n.putInt("Overheats",m.overheats);n.putInt("Inspects",m.inspects);n.putInt("Panel",m.panel);n.putBoolean("FirstBoot",m.firstDrawing);n.putBoolean("EchoHeld",m.held);n.putBoolean("EchoSecond",m.secondDone);n.putDouble("Longest",m.longest);n.putFloat("Heat",m.heatBase);n.putLong("HeatAt",m.heatAt);n.putLong("CooldownUntil",m.cooldownUntil);n.putLong("CoolEnd",m.forcedEnd);n.putBoolean("Equipped",!m.newItem);n.putBoolean("Bipod",m.bipod);n.putLong("Session",epoch);n.putLong("Deadline",m.deadline);n.putInt("Phase",m.phase.ordinal());
  var g=IGun.getIGunOrNull(s);if(g==null)return;g.setAttachmentLock(s,true);g.setCurrentAmmoCount(s,m.magazine());g.setBulletInBarrel(s,false);String suffix=stem(m);g.setGunDisplayId(s,Mod047.key("polaris"+suffix+(m.bipod?"_supported":"")+"_display"));
  var attachment=s.getOrCreateTagElement("AttachmentSCOPE"); if(!attachment.contains("id")){attachment.putString("id","tacz:attachment");attachment.putByte("Count",(byte)1);}var tag=attachment.getCompound("tag");if(tag.contains("ZoomNumber"))m.zoom=clamp(tag.getInt("ZoomNumber"),0,4);else tag.putInt("ZoomNumber",m.zoom);n.putInt("Zoom",m.zoom);tag.putString("AttachmentId","kordon_precision:horizon24"+suffix);attachment.put("tag",tag);
 }
}
