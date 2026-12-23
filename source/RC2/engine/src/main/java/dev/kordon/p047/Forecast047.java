package dev.kordon.p047;
/** Prediction of non-consuming presentation only. Actual game hits, flashes and shots never enter this class. */
public final class Forecast047{
 private String active;private long activeSeq=-1,expires;private final String[] echoed=new String[8];private final long[] ids=new long[8],until=new long[8];private int cursor;
 private void remember(String ev,long serial,long at){if(ev==null||serial<0)return;int i=cursor++&7;echoed[i]=ev;ids[i]=serial;until[i]=at+65;}
 public void reset(){active=null;activeSeq=-1;java.util.Arrays.fill(echoed,null);}
 public String begin(Machine.Input i,Machine.Mode m,Machine.Phase p,int ammo,int cap,long at,long serial){
  if(i==Machine.Input.CANCEL||(i==Machine.Input.RELEASE&&"prepare_eclipse".equals(active))){String undo=cancel();remember(undo,serial,at);return undo;}
  if(p!=Machine.Phase.IDLE||active!=null)return null;String ev=i==Machine.Input.RELOAD&&ammo<cap?(m==Machine.Mode.ECLIPSE?"reload_eclipse":ammo==0?"reload_empty":"reload_tactical"):i==Machine.Input.PRESS&&m==Machine.Mode.ECLIPSE&&ammo>0?"prepare_eclipse":null;
  if(ev!=null){active=ev;activeSeq=serial;expires=at+42;remember(ev,serial,at);}return ev;
 }
 public boolean accept(String event,long at,long serial){for(int i=0;i<echoed.length;i++){if(ids[i]==serial&&at<=until[i]&&event.equals(echoed[i])){echoed[i]=null;if(activeSeq==serial&&event.equals(active)){active=null;activeSeq=-1;}return true;}}return false;}
 public String reject(String event,long seq){if(seq!=activeSeq)return null;return switch(event){case "empty_trigger","mode_locked","no_ammo","not_ready","cancel_eclipse","reload_interrupt"->cancel();default->null;};}
 public String expire(long t){return active!=null&&t>expires?cancel():null;}
 private String cancel(){String was=active;active=null;activeSeq=-1;return was==null?null:was.equals("prepare_eclipse")?"cancel_eclipse":"reload_interrupt";}
}
