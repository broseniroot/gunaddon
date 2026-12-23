package dev.kordon.p047;
import java.util.IdentityHashMap;import net.minecraft.world.item.ItemStack;
public final class Panel047{
 private record Entry(long at,String[] rows){}
 private static final IdentityHashMap<ItemStack,Entry> entries=new IdentityHashMap<>();private static final String[] blank={"","",""};
 static void reset(){entries.clear();}
 static String get(int line,ItemStack s,long now){
  if(!Settings.display.get()||!ItemState.is(s)||line<0||line>2)return "";
  Entry saved=entries.get(s); if(saved!=null&&now>=saved.at&&now-saved.at<3)return saved.rows[line];
  String[] rows=snapshot(s,now);if(entries.size()>=24)entries.clear();entries.put(s,new Entry(now,rows));return rows[line];}
 public static String[] snapshot(ItemStack s,long now){if(!ItemState.is(s))return blank;var n=s.getTag().getCompound(ItemState.DATA);String[] rows=blank;
  if(n.hasUUID("Instance")){var r=Settings.R;int mode=ItemState.clamp(n.getInt("Mode"),0,2);int phi=ItemState.clamp(n.getInt("Phase"),0,Machine.Phase.values().length-1);int skin=ItemState.clamp(n.getInt("Skin"),0,4);
   rows=View047.panel(n.getInt("Panel"),Machine.Mode.values()[mode],Machine.Phase.values()[phi],n.getInt(mode==2?"Special":"Standard"),mode==2?r.rareCap:r.cap,Math.round(View047.temperature(n.getFloat("Heat"),n.getLong("HeatAt"),n.getLong("CoolEnd"),now,r)),n.getString("Serial"),skin,n.getInt("Shots"),n.getInt("Hits"),n.getInt("Overheats"),n.getDouble("Longest"),Math.floorMod(n.getInt("Inspects")-1,skin==4?4:3),n.getBoolean("FirstBoot"),n.getLong("Deadline")-now,n.getLong("NoticeUntil")>now?n.getString("Notice"):"");}
  return rows;
 }
}
