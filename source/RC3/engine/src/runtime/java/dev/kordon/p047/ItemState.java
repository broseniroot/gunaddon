package dev.kordon.p047;
import java.util.*;import com.tacz.guns.api.item.IGun;import com.tacz.guns.api.item.attachment.AttachmentType;import net.minecraft.resources.ResourceLocation;import net.minecraft.nbt.CompoundTag;import net.minecraft.world.item.ItemStack;
public final class ItemState {
 public static final ResourceLocation GUN=Mod047.key("polaris"),STD=Mod047.key("k12_standard"),RARE=Mod047.key("k12_eclipse");
 public static final String[] SKINS={"","_white","_dark","_rust","_solar"};public static final String DATA="kp047";
 public static boolean is(ItemStack s){var t=s.m_41783_();return t!=null&&GUN.toString().equals(t.m_128461_("GunId"))&&IGun.getIGunOrNull(s)!=null;}
 public static UUID id(ItemStack s){var t=s.m_41783_();if(t==null)return null;var n=t.m_128469_(DATA);return n.m_128403_("Instance")?n.m_128342_("Instance"):null;}
 public static Machine read(ItemStack s,long now){
   var n=s.m_41784_().m_128469_(DATA);boolean known=n.m_128403_("Instance");var m=new Machine(known?n.m_128342_("Instance"):UUID.randomUUID());var g=IGun.getIGunOrNull(s);
   m.standard=clamp(known?n.m_128451_("Standard"):(g==null?0:g.getCurrentAmmoCount(s)+(g.hasBulletInBarrel(s)?1:0)),0,Settings.R.cap);m.rare=clamp(n.m_128451_("Special"),0,Settings.R.rareCap);m.mode=Machine.Mode.values()[clamp(n.m_128451_("Mode"),0,2)];m.desired=m.mode;m.skin=clamp(n.m_128451_("Skin"),0,4);m.unlocks=(n.m_128451_("Unlocks")|s.m_41784_().m_128451_("kp047Unlocks")|1)&15;m.zoom=clamp(n.m_128451_("Zoom"),0,4);
   m.panel=clamp(n.m_128451_("Panel"),0,2);m.newItem=!known||!n.m_128471_("Equipped");m.heatBase=finite(n.m_128457_("Heat"));m.heatAt=clampTime(n.m_128454_("HeatAt"),now,0);m.cooldownUntil=clampTime(n.m_128454_("CooldownUntil"),now,1200);m.forcedEnd=clampTime(n.m_128454_("CoolEnd"),now,1200);m.shots=Math.max(0,n.m_128451_("Shots"));m.hits=Math.max(0,n.m_128451_("Hits"));m.overheats=Math.max(0,n.m_128451_("Overheats"));m.inspects=Math.max(0,n.m_128451_("Inspects"));m.longest=Math.max(0,Math.min(1024,n.m_128459_("Longest")));return m;
 }
 static float finite(float n){return Float.isFinite(n)?Math.max(0,Math.min(100,n)):0;}static long clampTime(long v,long now,int future){return Math.max(0,Math.min(v,now+future));}
 static int clamp(int i,int lo,int hi){return Math.max(lo,Math.min(hi,i));}
 static String stem(Machine m){return (m.mode==Machine.Mode.NEEDLE?"":m.mode==Machine.Mode.ECHO?"_echo":"_eclipse")+SKINS[m.skin];}
 public static void save(ItemStack s,Machine m,long epoch) {
  var n=s.m_41698_(DATA);n.m_128362_("Instance",m.id);n.m_128359_("Serial","047-"+m.id.toString().substring(0,8).toUpperCase(Locale.ROOT));n.m_128405_("Standard",m.standard);n.m_128405_("Special",m.rare);n.m_128405_("Mode",m.mode.ordinal());n.m_128405_("Skin",m.skin);n.m_128405_("Unlocks",m.unlocks);n.m_128405_("Zoom",m.zoom);n.m_128405_("Shots",m.shots);n.m_128405_("Hits",m.hits);n.m_128405_("Overheats",m.overheats);n.m_128405_("Inspects",m.inspects);n.m_128405_("Panel",m.panel);n.m_128379_("FirstBoot",m.firstDrawing);n.m_128379_("EchoHeld",m.held);n.m_128379_("EchoSecond",m.secondDone);n.m_128347_("Longest",m.longest);n.m_128350_("Heat",m.heatBase);n.m_128356_("HeatAt",m.heatAt);n.m_128356_("CooldownUntil",m.cooldownUntil);n.m_128356_("CoolEnd",m.forcedEnd);n.m_128379_("Equipped",!m.newItem);n.m_128379_("Bipod",m.bipod);n.m_128356_("Session",epoch);n.m_128356_("Deadline",m.deadline);n.m_128405_("Phase",m.phase.ordinal());
  var g=IGun.getIGunOrNull(s);if(g==null)return;g.setAttachmentLock(s,true);g.setCurrentAmmoCount(s,m.magazine());g.setBulletInBarrel(s,false);String suffix=stem(m);g.setGunDisplayId(s,Mod047.key("polaris"+suffix+(m.bipod?"_supported":"")+"_display"));
  var attachment=s.m_41698_("AttachmentSCOPE"); if(!attachment.m_128441_("id")){attachment.m_128359_("id","tacz:attachment");attachment.m_128344_("Count",(byte)1);}var tag=attachment.m_128469_("tag");if(tag.m_128441_("ZoomNumber"))m.zoom=clamp(tag.m_128451_("ZoomNumber"),0,4);else tag.m_128405_("ZoomNumber",m.zoom);n.m_128405_("Zoom",m.zoom);tag.m_128359_("AttachmentId","kordon_precision:horizon24"+suffix);attachment.m_128365_("tag",tag);
 }
}
