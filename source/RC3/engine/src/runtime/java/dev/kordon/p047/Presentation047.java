package dev.kordon.p047;
import java.util.UUID;import java.util.Objects;import java.util.function.Consumer;
/** A bounded mail slot for presentation cues. The TaCZ display owns its machine; it is initialized by the renderer, not by networking. No game decisions here. */
public final class Presentation047{
 private static final int LIMIT=16;
 private final String[] name=new String[LIMIT];private final UUID[] owner=new UUID[LIMIT];private final long[] session=new long[LIMIT];private final int[] mode=new int[LIMIT],support=new int[LIMIT],until=new int[LIMIT];private int size;
 public int size(){return size;}
 private void remove(int i){for(int j=i+1;j<size;j++){name[j-1]=name[j];owner[j-1]=owner[j];session[j-1]=session[j];mode[j-1]=mode[j];support[j-1]=support[j];until[j-1]=until[j];}name[--size]=null;owner[size]=null;}
 public void clear(){while(size!=0)remove(size-1);}
 public void retainOwner(UUID who){for(int j=size-1;j>=0;j--)if(!Objects.equals(who,owner[j]))remove(j);}
 public void retain(UUID who,long epoch){for(int j=size-1;j>=0;j--)if(!Objects.equals(who,owner[j])||session[j]!=epoch)remove(j);}
 public void expire(int tick){for(int j=size-1;j>=0;j--)if(tick>until[j])remove(j);}
 private static int group(String e){if(e.equals("first_equip")||e.equals("draw"))return 1;if(e.startsWith("aim_in_")||e.equals("aim_out"))return 2;if(e.startsWith("bipod_"))return 3;if(e.startsWith("breath_"))return 4;if(e.startsWith("heat_"))return 5;if(e.startsWith("zoom_"))return 6;return 0;}
 private static boolean drawable(String e){return switch(e){case "first_equip","draw","fire_needle","fire_echo_first","fire_echo_second","fire_eclipse","prepare_eclipse","ready_eclipse","cancel_eclipse","cancel_echo","reload_tactical","reload_empty","reload_eclipse","reload_interrupt","empty_trigger","check_magazine","inspect_standard","inspect_diagnostic","inspect_service","inspect_rare","mode_needle_to_echo","mode_echo_to_eclipse","mode_eclipse_to_needle","mode_echo_to_needle","mode_needle_to_eclipse","mode_eclipse_to_echo","mode_ready","bipod_deploy","bipod_retract","bipod_sync","aim_in_needle","aim_in_echo","aim_in_eclipse","aim_out","zoom_in","zoom_out","breath_hold","breath_recovery","heat_sync_open","heat_sync_close","heat_vent_open","heat_vent_close","cooling_start","cooling_end"->true;default->false;};}
 public void offer(UUID who,long epoch,String e,int wantedMode,int tick){if(who==null||!drawable(e))return;expire(tick);
  int g=group(e);int leg=e.equals("bipod_deploy")?1:e.equals("bipod_retract")?0:-1;boolean removedPrepare=false,removedReload=false;
  for(int j=size-1;j>=0;j--){if(!who.equals(owner[j])||session[j]!=epoch)continue;String old=name[j];
   if(g!=0&&group(old)==g){if(g==1&&old.equals("first_equip")&&e.equals("draw"))return;remove(j);continue;}
   if(e.equals("cancel_eclipse")&&(old.equals("prepare_eclipse")||old.equals("ready_eclipse"))){if(old.equals("prepare_eclipse"))removedPrepare=true;remove(j);continue;}
   if(e.equals("reload_interrupt")&&old.startsWith("reload_")&&!old.equals("reload_interrupt")){removedReload=true;remove(j);continue;}
   if(e.equals("mode_ready")&&old.startsWith("mode_")&&!old.equals("mode_ready")){remove(j);continue;}
  }
  if(removedPrepare||removedReload)return;
  if(size==LIMIT)remove(0);int i=size++;owner[i]=who;session[i]=epoch;name[i]=e;mode[i]=wantedMode;support[i]=leg;
  until[i]=tick+(e.startsWith("fire_")||e.equals("empty_trigger")?6:g==1?42:20);
 }
 /** Retry queued events only after TaCZ initialized the exact displayed owner/mode/support. Never replay old shots on another item. */
 public void drain(UUID who,long epoch,int actualMode,boolean bipod,int tick,boolean ready,Consumer<String> action){expire(tick);if(!ready||who==null)return;for(int j=0;j<size;){
  if(!who.equals(owner[j])||session[j]!=epoch||(mode[j]>=0&&mode[j]!=actualMode)||(support[j]>=0&&((support[j]==1)!=bipod))){j++;continue;}
  String e=name[j];remove(j);action.accept(e);
 }}
}
