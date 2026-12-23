-- Kordon original pose and event dispatcher. Native TaCZ owns view/camera/hands/aim anchors.
local base = require('tacz_default_state_machine_v2')
local stage = {}
function stage.entry(m,c) m.k47_bolt=nil; m.k47_shell=nil; m.k47_loop=nil; m.k47_prevads=false; end
function stage.transition(m,c,input)
 if type(input)~='string' or string.sub(input,1,4)~='k47:' then return end
 local ev=string.sub(input,5)
 local track=c:getTrack(base.STATIC_TRACK_LINE,base.PARALLEL_TRACK_3)
 local loop=(ev=='ready_eclipse' or ev=='cooling_loop')
 if ev=='ready_eclipse' then ev='ready_eclipse' end
 if ev=='cancel_echo' or ev=='mode_ready' then m.k47_bolt=nil end
 if ev=='cooling_start' then m.k47_loop=c:getCurrentTimestamp()+300 end
 if ev=='cooling_end' then m.k47_loop=nil end
 if ev=='fire_needle' then m.k47_bolt=c:getCurrentTimestamp()+230;m.k47_shell=c:getCurrentTimestamp()+520 end
 if ev=='fire_echo_first' or ev=='fire_echo_second' or ev=='fire_eclipse' then m.k47_shell=c:getCurrentTimestamp()+190 end
 if ev=='fire_eclipse' then m.k47_rec=c:getCurrentTimestamp()+480 end
 if ev=='mode_ready' or ev=='support_missing' or ev=='no_ammo' or ev=='magazine_click' then return end
 if ev=='bipod_deploy' or ev=='bipod_retract' then track=c:getTrack(base.STATIC_TRACK_LINE,base.PARALLEL_TRACK_2) end
 c:runAnimation(ev,track,false,loop and PLAY_ONCE_HOLD or PLAY_ONCE_STOP,.06)
end
function stage.update(m,c)
 local n=c:getCurrentTimestamp();local tr=c:getTrack(base.STATIC_TRACK_LINE,base.PARALLEL_TRACK_3)
 if m.k47_bolt and n>=m.k47_bolt then m.k47_bolt=nil;c:runAnimation('bolt_needle',tr,false,PLAY_ONCE_STOP,.07) end
 if m.k47_shell and n>=m.k47_shell then m.k47_shell=nil;c:popShellFrom(0) end
 if m.k47_rec and n>=m.k47_rec then m.k47_rec=nil;c:runAnimation('recover_eclipse',tr,false,PLAY_ONCE_STOP,.09) end
 if m.k47_loop and n>=m.k47_loop then m.k47_loop=nil;c:runAnimation('cooling_loop',tr,false,PLAY_ONCE_HOLD,.09) end
end
local M=setmetatable({}, {__index=base})
function M:states() local s=base.states(self);s[#s+1]=stage;return s end
return M
