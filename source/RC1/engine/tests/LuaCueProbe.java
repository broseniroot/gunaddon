import org.luaj.vm2.*;import org.luaj.vm2.lib.ZeroArgFunction;import org.luaj.vm2.lib.jse.JsePlatform;import java.nio.file.*;
/** Actual LuaJ from the local TaCZ install. Real standard scripts; instrumented presentation context, not a game render. */
public final class LuaCueProbe{
 public static void main(String[] a)throws Exception{Globals g=JsePlatform.standardGlobals();LuaValue base=g.load(Files.readString(Path.of(a[0])),"installed_tacz_base").call();g.get("package").get("preload").set("tacz_default_state_machine_v2",new ZeroArgFunction(){public LuaValue call(){return base;}});
   LuaValue item=g.load(Files.readString(Path.of(a[1])),"kordon_precision/polaris047").call();g.set("item",item);
   String checks="""
    PLAY_ONCE_HOLD=0; PLAY_ONCE_STOP=1
    local states=item:states(); assert(#states==9); local stage=states[9]; local m={}; local ctx={clock=0,clips={},shells=0}
    function ctx:getTrack(a,b) assert(type(a)=='number' and type(b)=='number'); return 10+b end
    function ctx:getCurrentTimestamp() return self.clock end
    function ctx:runAnimation(name,tr,blend,mode,transition) assert(type(name)=='string' and tr~=nil); self.clips[#self.clips+1]=name end
    function ctx:popShellFrom(n) assert(n==0); self.shells=self.shells+1 end
    stage.entry(m,ctx);stage.transition(m,ctx,'k47:fire_needle');assert(ctx.clips[1]=='fire_needle')
    ctx.clock=235;stage.update(m,ctx);assert(ctx.clips[2]=='bolt_needle' and ctx.shells==0)
    ctx.clock=549;stage.update(m,ctx);assert(ctx.shells==1);stage.update(m,ctx);assert(ctx.shells==1)
    stage.transition(m,ctx,'k47:fire_echo_first');ctx.clock=775;stage.update(m,ctx);assert(ctx.shells==2)
    stage.transition(m,ctx,'k47:prepare_eclipse');stage.transition(m,ctx,'k47:cancel_eclipse');assert(ctx.clips[#ctx.clips]=='cancel_eclipse' and ctx.shells==2)
    stage.transition(m,ctx,'k47:fire_eclipse');ctx.clock=1300;stage.update(m,ctx);assert(ctx.clips[#ctx.clips]=='recover_eclipse' and ctx.shells==3)
    stage.transition(m,ctx,'k47:cooling_start');ctx.clock=1605;stage.update(m,ctx);assert(ctx.clips[#ctx.clips]=='cooling_loop');stage.transition(m,ctx,'k47:cooling_end')
    local n=#ctx.clips;stage.transition(m,ctx,'not_ours');assert(#ctx.clips==n);return 'PASS real LuaJ/installed base: 9 states, own event dispatch, bolt timer, 3 ejections, cancel, recovery, cooling, unrelated input ignored. Instrumented presentation context only.'
    """;System.out.println(g.load(checks,"cue_probe").call().tojstring());
 }
}
