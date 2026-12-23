-- Original Minecraft-only presentation dispatcher; TaCZ provides real locators, lens and locomotion.
-- Authoritative item state never changes here. All UI/HUD-only events are deliberately dropped.
local b = require('tacz_default_state_machine_v2')
local st = {}
local A={
 first_equip=true,draw=true,fire_needle=true,fire_echo_first=true,fire_echo_second=true,fire_eclipse=true,
 prepare_eclipse=true,ready_eclipse=true,cancel_eclipse=true,cancel_echo=true,reload_tactical=true,reload_empty=true,
 reload_eclipse=true,reload_interrupt=true,empty_trigger=true,check_magazine=true,inspect_standard=true,
 inspect_diagnostic=true,inspect_service=true,inspect_rare=true
}
local D={mode_needle_to_echo=true,mode_echo_to_eclipse=true,mode_eclipse_to_needle=true,
 mode_echo_to_needle=true,mode_needle_to_eclipse=true,mode_eclipse_to_echo=true}
local ADS={aim_in_needle=true,aim_in_echo=true,aim_in_eclipse=true,aim_out=true}
local function t(c,k)
 if k=='action' then return c:getTrack(b.STATIC_TRACK_LINE,b.MAIN_TRACK)
 elseif k=='mode' then return c:getTrack(b.STATIC_TRACK_LINE,b.PARALLEL_TRACK_1)
 elseif k=='support' then return c:getTrack(b.STATIC_TRACK_LINE,b.PARALLEL_TRACK_2)
 elseif k=='ads' then return c:getTrack(b.BLENDING_TRACK_LINE,b.BLEND_TRACK_1)
 elseif k=='focus' then return c:getTrack(b.STATIC_TRACK_LINE,b.PARALLEL_TRACK_5)
 elseif k=='breath' then return c:getTrack(b.BLENDING_TRACK_LINE,b.BLEND_TRACK_2)
 else return c:getTrack(b.BLENDING_TRACK_LINE,b.BLEND_TRACK_3) end
end
local function play(c,k,clip,policy,fade)
 c:runAnimation(clip,t(c,k),k=='ads' or k=='breath' or k=='thermal',policy or PLAY_ONCE_STOP,fade or .055)
end
-- Native stopAnimation only stops the source runner; a queued crossfade target may still run.
-- Removing our own cached channel cuts both runners. Never touches TaCZ channels of another item.
local function drop(c,k) c:getStateMachine():getAnimationController():removeAnimation(t(c,k)) end
local owned={'action','mode','support','ads','focus','breath','thermal'}
local function reset_tracks(c,keep)
 for _,k in ipairs(owned)do if k~='action' or not keep then drop(c,k)end end
 c:getStateMachine():getAnimationController():removeAnimation(c:getTrack(b.BLENDING_TRACK_LINE,b.MOVEMENT_TRACK))
end
local function neutral(c)
 if not c:isStopped(t(c,'action')) then play(c,'action','static_idle',PLAY_ONCE_STOP,.17) end
end
local function action_fade(ev)
 if ev:sub(1,5)=='fire_' then return .025 elseif ev:sub(1,8)=='inspect_' then return .19
 elseif ev:sub(1,7)=='reload_' then return .16 elseif ev=='prepare_eclipse' or ev=='cancel_eclipse' or ev=='ready_eclipse' then return .13
 elseif ev=='first_equip' or ev=='draw' then return .12 else return .075 end
end
local function clear(m) m.kShell={};m.kBolt=nil;m.kRecover=nil;m.kCool=nil;m.kInspect=false;m.kCooling=false end
local function idle_cross(m,c)
 if m.kInspect then m.kInspect=false;c:setShouldHideCrossHair(false) end
end
function st.entry(m,c) reset_tracks(c,false);clear(m);m.kAway=false;m.kDraw=false;m.kPuttingAway=false;m.main_track_states.allow_run_overlay=false
 -- A returning support/skin display is newly initialized by TaCZ. Reconstruct steady presentation silently, never re-play startup Foley.
 local n=c:getNbtAccessor()
 if n and n:contains("kp047") then
  local state=n:getCompound("kp047"):getInt("Phase")
  if state==6 then play(c,'action','ready_eclipse',LOOP,0)
  elseif state==8 then m.kCooling=true;play(c,'thermal','cooling_loop',LOOP,0) end
 end
end
local function shell(m,when)
 -- Normally at most two pending, even for the optional restricted accelerated presentation.
 if #m.kShell<12 then m.kShell[#m.kShell+1]=when;table.sort(m.kShell) end
end
function st.transition(m,c,input)
 if input==INPUT_PUT_AWAY then
  idle_cross(m,c);clear(m);m.kAway=true;m.kDraw=false;m.kPuttingAway=true
  reset_tracks(c,true)
  -- TaCZ can allot less than the full clip when the hotbar is switched rapidly.
  local window=math.min(.65,math.max(0,c:getPutAwayTime()))
  play(c,'action','put_away',PLAY_ONCE_HOLD,math.min(.18,window*.45))
  c:setAnimationProgress(t(c,'action'),1,true);c:adjustAnimationProgress(t(c,'action'),-window,false);return
 end
 if input==INPUT_DRAW then m.kAway=false;return end -- confirmed draw/first_equip owns clip and its Foley; no doubling
 if m.kAway or type(input)~='string' or input:sub(1,4)~='k47:' then return end
 local ev=input:sub(5);local now=c:getCurrentTimestamp()
 if A[ev] then
  if ev=='first_equip' or ev=='draw' then if m.kDraw then return end;m.kDraw=true end
  idle_cross(m,c)
  if ev:sub(1,8)=='inspect_' then c:setShouldHideCrossHair(true);m.kInspect=true end
  if ev=='fire_needle' then m.kBolt=now+230;shell(m,now+690)
  elseif ev=='fire_eclipse' then m.kRecover=now+480;shell(m,now+1440)
  elseif ev=='fire_echo_first' or ev=='fire_echo_second' then shell(m,now+190)
  elseif ev=='cancel_eclipse' then m.kRecover=nil end
  -- Our full draw/inspect clips rotate root; unlike stock kit these cannot share an additive sprint pose.
  m.main_track_states.allow_run_overlay=(ev=='reload_empty' or ev=='reload_tactical' or ev=='reload_eclipse')
  play(c,'action',ev,ev=='ready_eclipse' and LOOP or PLAY_ONCE_STOP,action_fade(ev));return
 end
 if D[ev] then idle_cross(m,c);m.kBolt=nil;m.kRecover=nil;neutral(c);play(c,'mode',ev,PLAY_ONCE_HOLD,.10);return end
 if ev=='mode_ready' then drop(c,'mode');return end
 if ev=='bipod_sync' then drop(c,'support');return end
 if ev=='bipod_deploy' or ev=='bipod_retract' then
  local baked=c:getStateMachineParams().k47_baked_bipod==true
  local clip=ev
  if baked then clip=ev=='bipod_deploy' and 'bipod_deploy_settle' or 'bipod_retract_from_supported' end
  local finalMatches=baked==(ev=='bipod_deploy')
  play(c,'support',clip,finalMatches and PLAY_ONCE_STOP or PLAY_ONCE_HOLD,.035);return
 end
 if ADS[ev] then if m.kInspect then idle_cross(m,c);neutral(c) end;play(c,'ads',ev);return end
 if ev=='zoom_in' or ev=='zoom_out' then play(c,'focus',ev);return end
 if ev=='breath_hold' or ev=='breath_recovery' then play(c,'breath',ev);return end
 if ev=='heat_sync_open' or ev=='heat_sync_close' or ev=='heat_vent_open' or ev=='heat_vent_close' then
  if m.kCooling then return end
  if ev=='heat_sync_close' then drop(c,'thermal')
  elseif ev=='heat_sync_open' then play(c,'thermal','heat_vent_held',LOOP,0)
  else play(c,'thermal',ev,ev=='heat_vent_open' and PLAY_ONCE_HOLD or PLAY_ONCE_STOP) end;return
 end
 if ev=='cooling_start' then m.kCooling=true;play(c,'thermal',ev);m.kCool=now+420;return end
 if ev=='cooling_end' then m.kCool=nil;m.kCooling=false;play(c,'thermal',ev);return end
end
function st.update(m,c)
 if m.kAway then return end
 if m.main_track_states.allow_run_overlay and c:isStopped(t(c,'action')) then m.main_track_states.allow_run_overlay=false end
 local now=c:getCurrentTimestamp()
 if m.kBolt and now>=m.kBolt then m.kBolt=nil;play(c,'action','bolt_needle',PLAY_ONCE_STOP,.065) end
 if m.kRecover and now>=m.kRecover then m.kRecover=nil;play(c,'action','recover_eclipse',PLAY_ONCE_STOP,.07) end
 if m.kCool and now>=m.kCool then m.kCool=nil;play(c,'thermal','cooling_loop',LOOP,.055) end
 while m.kShell[1] and now>=m.kShell[1] do table.remove(m.kShell,1);c:popShellFrom(0) end
 if m.kInspect and c:isStopped(t(c,'action')) then idle_cross(m,c) end
end
function st.exit(m,c) idle_cross(m,c);reset_tracks(c,m.kPuttingAway==true);clear(m);m.kAway=true end
local M=setmetatable({}, {__index=b})
function M:states() return {self.base_track_state,self.bolt_caught_states.normal,st,self.movement_track_states.idle} end
function M:exit(c) st.exit(self,c) end
return M
