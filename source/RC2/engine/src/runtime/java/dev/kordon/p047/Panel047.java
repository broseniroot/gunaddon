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
 public static String[] snapshot(ItemStack s,long now){if(!ItemState.is(s))return blank;var n=s.m_41783_().m_128469_(ItemState.DATA);String[] rows=blank;
  if(n.m_128403_("Instance")){var r=Settings.R;int mode=ItemState.clamp(n.m_128451_("Mode"),0,2);int phi=ItemState.clamp(n.m_128451_("Phase"),0,Machine.Phase.values().length-1);int skin=ItemState.clamp(n.m_128451_("Skin"),0,4);
   rows=View047.panel(n.m_128451_("Panel"),Machine.Mode.values()[mode],Machine.Phase.values()[phi],n.m_128451_(mode==2?"Special":"Standard"),mode==2?r.rareCap:r.cap,Math.round(View047.temperature(n.m_128457_("Heat"),n.m_128454_("HeatAt"),n.m_128454_("CoolEnd"),now,r)),n.m_128461_("Serial"),skin,n.m_128451_("Shots"),n.m_128451_("Hits"),n.m_128451_("Overheats"),n.m_128459_("Longest"),Math.floorMod(n.m_128451_("Inspects")-1,skin==4?4:3),n.m_128471_("FirstBoot"),n.m_128454_("Deadline")-now,n.m_128454_("NoticeUntil")>now?n.m_128461_("Notice"):"");}
  return rows;
 }
}
