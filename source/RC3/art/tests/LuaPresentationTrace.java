import org.luaj.vm2.*;import org.luaj.vm2.lib.ZeroArgFunction;import org.luaj.vm2.lib.jse.JsePlatform;import java.nio.file.*;
/** Invokes the actual installed LuaJ/TaCZ movement, entry, exit, and presentation code. No GL or network. */
public class LuaPresentationTrace{
 public static void main(String[] a)throws Exception{
  Globals g=JsePlatform.standardGlobals();
  LuaValue base=g.load(Files.readString(Path.of(a[0])),"installed_tacz_default_state_machine_v2").call();
  g.get("package").get("preload").set("tacz_default_state_machine_v2",new ZeroArgFunction(){public LuaValue call(){return base;}});
  g.set("item",g.load(Files.readString(Path.of(a[1])),"kordon_presentation").call());
  g.set("assets",g.load(Files.readString(Path.of(a[2])),"asset_manifest").call());
  System.out.println(g.load(Files.readString(Path.of(a[3])),"entrypoint_test").call().tojstring());
 }
}
