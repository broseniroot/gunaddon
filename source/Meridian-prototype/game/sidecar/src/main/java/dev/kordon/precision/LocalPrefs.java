package dev.kordon.precision;
import java.nio.file.*;
import java.io.*;
import java.util.Properties;
import java.nio.charset.StandardCharsets;
import net.minecraftforge.fml.loading.FMLPaths;
/** Small per-client preferences. Never touches options.txt, the launcher or Forge key mappings. */
final class LocalPrefs {
    static boolean initialized, hud=true, sway=true, breathe=true, support=true, light=true, dynamic=true, audio=true;
    static boolean load() {
        Properties p=new Properties(); Path file=file();
        if(Files.isRegularFile(file))try(Reader r=Files.newBufferedReader(file,StandardCharsets.UTF_8)){p.load(r);}catch(IOException|IllegalArgumentException e){initialized=true;return false;}
        hud=read(p,"hud",true);sway=read(p,"sway",true);breathe=read(p,"breath",true);support=read(p,"support",true);light=read(p,"light",true);dynamic=read(p,"dynamic",true);audio=read(p,"audio",true);
        initialized=true;return true;
    }
    static void init(){if(!initialized)load();}
    private static boolean read(Properties p,String k, boolean d){String v=p.getProperty(k);return v==null?d:"true".equalsIgnoreCase(v.strip());}
    private static Path file(){return FMLPaths.CONFIGDIR.get().resolve("kordon-precision-client.properties");}
    static boolean save(){
        Path file=file(), tmp=null;
        try {
            Files.createDirectories(file.getParent());tmp=Files.createTempFile(file.getParent(),"kordon-precision.",".tmp");
            String body="# Только интерфейс Поляриса; параметры true/false. Стрельбу, права и управление этот файл не меняет.\n"+
                "# HUD; колебание; задержка дыхания; дополнительная опора лёжа; подсветка; динамические отметки\n"+
                "hud="+hud+"\nsway="+sway+"\nbreath="+breathe+"\nsupport="+support+"\nlight="+light+"\ndynamic="+dynamic+"\naudio="+audio+"\n";
            Files.writeString(tmp,body,StandardCharsets.UTF_8);
            try {Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);}
            catch(AtomicMoveNotSupportedException e){Files.move(tmp,file,StandardCopyOption.REPLACE_EXISTING);}
            return true;
        } catch(IOException e){return false;} finally {if(tmp!=null)try{Files.deleteIfExists(tmp);}catch(IOException ignored){}}
    }
}
