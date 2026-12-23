-- Offline integration against the actual TaCZ default/manual modules via its bundled LuaJ interpreter.
-- The argument is the installed default gunpack's assets/tacz/scripts directory, not a copy to publish.
local native=assert(arg[1]); local own=assert(arg[2])
package.preload['tacz_default_state_machine_v2']=assert(loadfile(native..'/default_state_machine_v2.lua'))
package.preload['tacz_manual_action_state_machine']=assert(loadfile(native..'/manual_action_state_machine.lua'))
PLAY_ONCE_HOLD=41;PLAY_ONCE_STOP=42;INPUT_BOLT='bolt'
local nativeManual=require('tacz_manual_action_state_machine');local module=assert(loadfile(own))()
local n=0;local function test(condition,label) assert(condition,label);n=n+1;print("PASS "..label) end
local states=module:states();local baseline=nativeManual:states()
test(#states==#baseline+1,'real default plus exactly one own pose state')
for i,s in ipairs(baseline) do assert(s==states[i]) end
test(module.main_track_states==nativeManual.main_track_states,'native manual state identity retained')
local pose=states[#states]
local ctx={ts=0,enabled=true,lying=false,ground=true,aiming=true,moving=false,events={},pop=0}
function ctx:getCurrentTimestamp() return self.ts end
function ctx:getStateMachineParams() return {kp_animate_bipod=self.enabled,bolt_shell_ejecting_time=.45} end
function ctx:isCrawl() return self.lying end
function ctx:isOnGround() return self.ground end
function ctx:isAiming() return self.aiming end
function ctx:isInputLeft() return self.moving end
function ctx:isInputRight() return false end
function ctx:isInputUp() return false end
function ctx:isInputDown() return false end
function ctx:getTrack(line,track) assert(line==module.STATIC_TRACK_LINE and track~=nil); return track end
function ctx:runAnimation(name,track,invert,mode,t) self.events[#self.events+1]={name,track,mode};end
function ctx:popShellFrom() self.pop=self.pop+1 end
function ctx:trigger(input) self.input=input end
pose.entry(module,ctx);pose.update(module,ctx);test(#ctx.events==0,'standing does not deploy')
ctx.ts=100;ctx.lying=true;pose.update(module,ctx)
test(#ctx.events==1 and ctx.events[1][1]=='bipod_deploy' and ctx.events[1][3]==PLAY_ONCE_HOLD,'supported deploy holds last frame')
ctx.ts=150;ctx.moving=true;pose.update(module,ctx);test(#ctx.events==1,'sampling throttle')
ctx.ts=201;pose.update(module,ctx);test(#ctx.events==2 and ctx.events[2][1]=='bipod_fold','move folds once')
ctx.ts=320;pose.update(module,ctx);test(#ctx.events==2,'no replay per tick')
ctx.enabled=false;ctx.moving=false;ctx.ts=470;pose.update(module,ctx);test(#ctx.events==2,'configuration disables visual state changes')
-- The extension inherits this exact upstream handler; drive its native bolt transition alongside our state.
local idle=module.main_track_states.idle;local bolt=idle.transition(module,ctx,INPUT_BOLT)
test(bolt==module.main_track_states.bolt and ctx.events[#ctx.events][1]=='bolt','native bolt transition plays a bolt clip')
bolt.entry(module,ctx);ctx.ts=ctx.ts+250;bolt.update(module,ctx);test(ctx.pop==0,'no premature empty-case effect')
ctx.ts=ctx.ts+300;bolt.update(module,ctx);bolt.update(module,ctx)
test(ctx.pop==1 and ctx.input==module.INPUT_BOLT_RETREAT,'native bolt sends exactly one retreat')
test(bolt.transition(module,ctx,ctx.input)==idle,'native bolt returns to ready state')
print('ok '..n)
local before=#ctx.events
pose.transition(module,ctx,"kordon_precision_zoom_step");pose.transition(module,ctx,"kordon_precision_breath_hold")
test(#ctx.events==before+2 and ctx.events[before+1][1]=='zoom_step' and ctx.events[before+2][1]=='breath_hold','both local presentation triggers reach their original clips')
pose.transition(module,ctx,'foreign');test(#ctx.events==before+2,'unrelated input ignored')
