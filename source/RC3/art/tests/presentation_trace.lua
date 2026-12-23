PLAY_ONCE_HOLD,PLAY_ONCE_STOP,LOOP=1,2,3
INPUT_DRAW='draw';INPUT_PUT_AWAY='put_away';INPUT_BOLT='bolt';INPUT_INSPECT='inspect';INPUT_RELOAD='reload';INPUT_SHOOT='shoot'
INPUT_IDLE='idle';INPUT_RUN='run';INPUT_WALK='walk';INPUT_BAYONET_STOCK='unused1';INPUT_BAYONET_PUSH='unused2';INPUT_BAYONET_MUZZLE='unused3'
local list={};local seen={};local C={clock=0,held={},motion='idle',action='',clips={},shells=0,hiding=false,baked=false}
local function ck(x,a)assert(x,a);list[#list+1]=a end
function C:getTrack(a,b)assert(type(a)=='number' and type(b)=='number');return 100*a+b end
function C:ensureTrackLineSize(n)assert(n==3)end
function C:ensureTracksAmount(l,n)assert(n>0)end
function C:getCurrentTimestamp()return self.clock end
function C:runAnimation(n,tr,blend,policy,fade)
 assert(assets[n], 'attempt to play missing clip '..n);assert(tr~=nil and type(blend)=='boolean' and type(policy)=='number')
 self.held[tr]={n=n,starting=self.clock,ends=self.clock+assets[n]*1000,policy=policy,mix=blend};self.clips[#self.clips+1]={n,tr,policy};seen[n]=true
end
function C:stopAnimation(tr)self.held[tr]=nil end
function C:isStopped(tr)local o=self.held[tr];return not o or (o.policy==PLAY_ONCE_STOP and self.clock>=o.ends)end
function C:isHolding(tr)local o=self.held[tr];return o and o.policy==PLAY_ONCE_HOLD and self.clock>=o.ends end
function C:popShellFrom(id)assert(id==0);self.shells=self.shells+1 end
function C:getStateMachineParams()return {k47_baked_bipod=self.baked}end
function C:setShouldHideCrossHair(x)self.hiding=x end
function C:hasBulletInBarrel()return false end
function C:getAmmoCount()return self.ammo or 5 end
function C:getShootCoolDown()return 0 end
function C:isOnGround()return not self.air end
function C:getAimingProgress()return self.ads and 1 or 0 end
function C:isInputUp()return self.direction=='up' end
function C:isInputDown()return self.direction=='down' end
function C:isInputLeft()return self.direction=='left' end
function C:isInputRight()return self.direction=='right' end
function C:anchorWalkDist()end;function C:getWalkDist()return self.clock/400 end
function C:getNbtAccessor()if not self.savedPhase then return nil end;local n={};function n:contains(k)return k=='kp047'end;function n:getCompound(k)assert(k=='kp047');return self end;function n:getInt(k)assert(k=='Phase');return C.savedPhase end;return n end
function C:getStateMachine()return self end;function C:getAnimationController()return self end
function C:removeAnimation(tr)self.held[tr]=nil end
function C:getPutAwayTime()return self.putWindow or .65 end
function C:adjustAnimationProgress(tr,p,norm)self.adjusted={tr,p,norm}end
function C:setAnimationProgress(tr,p,norm)self.positioned={tr,p,norm}end
local init=item:states();local active={}
local function evt(event)
 for i,s in ipairs(active)do if s.transition then local n=s.transition(item,C,event);if n then if s.exit then s.exit(item,C)end;active[i]=n;if n.entry then n.entry(item,C)end end end end
end
function C:trigger(s)evt(s)end
local function dt(ms)C.clock=C.clock+ms;for _,s in ipairs(active)do if s.update then s.update(item,C)end end end
local function trig(e)evt('k47:'..e)end
local function last()return C.clips[#C.clips][1]end
local function has(n)local count=0;for _,v in ipairs(C.clips)do if v[1]==n then count=count+1 end end;return count end
local function lane(n)for i=#C.clips,1,-1 do if C.clips[i][1]==n then return C.clips[i][2] end end end
local function plays(e,want)trig(e);ck(last()==(want or e),e..' -> '..(want or e))end
item:initialize(C);for _,s in ipairs(init)do active[#active+1]=s;if s.entry then s.entry(item,C)end end;dt(1)
ck(seen.static_idle and seen.idle,'real native standard idle and skin-retaining rest')
evt(INPUT_DRAW);plays('first_equip');trig('first_equip');evt(INPUT_DRAW);ck(has('first_equip')==1 and has('draw')==0,'first acquisition does not double draw/audio')
dt(2450);evt(INPUT_PUT_AWAY);ck(last()=='put_away','native item deselect plays putaway');evt(INPUT_DRAW);plays('draw')
dt(901);evt(INPUT_WALK);for _,x in ipairs({{'up','walk_forward'},{'down','walk_backward'},{'left','walk_sideway'},{'aim','walk_aiming'}})do
 C.direction=x[1];C.ads=x[1]=='aim';dt(1);ck(last()==x[2],'real TaCZ movement: '..x[2])end
C.ads=false;evt(INPUT_RUN);ck(last()=='run_start','sprint enters');dt(430);ck(last()=='run','sprint loops');C.air=true;dt(10);ck(last()=='run_hold','airborne variant');C.air=false;dt(10);evt(INPUT_IDLE);ck(last()=='run_end','sprint exits')
dt(500);evt(INPUT_SHOOT);evt(INPUT_RELOAD);evt(INPUT_INSPECT);evt(INPUT_BOLT);ck(C.shells==0 and has('shoot')==0,'native action echo cannot create extra casings/reload or sound')
plays('aim_in_needle');plays('fire_needle');plays('zoom_in');plays('breath_hold');ck(lane('fire_needle')~=lane('zoom_in') and lane('fire_needle')~=lane('aim_in_needle') and lane('breath_hold')~=lane('zoom_in'),'distinct action, zoom, ADS and breathing tracks')
dt(231);ck(last()=='bolt_needle','single automatic timed visual cycle');dt(460);ck(C.shells==1,'Needle casing aligns with authored animation and is unique');dt(100);ck(C.shells==1,'no repeated casing')
plays('aim_out');plays('aim_in_echo');plays('zoom_out');plays('breath_recovery');plays('fire_echo_first');plays('cancel_echo');dt(200);ck(C.shells==2 and not seen.fire_echo_second,'cancel does not invent second echo or shell')
plays('fire_echo_first');dt(100);plays('fire_echo_second');dt(250);ck(C.shells==4,'distinct outstanding confirmed shots retain both cosmetic shells')
for _,x in ipairs({'needle_to_echo','echo_to_eclipse','eclipse_to_needle','echo_to_needle','needle_to_eclipse','eclipse_to_echo'})do;local n='mode_'..x;plays(n);local tr=lane(n);ck(C.held[tr].policy==PLAY_ONCE_HOLD,'holds transition endpoint: '..x);trig('mode_ready');ck(C:isStopped(tr),'clears mode after server display swap: '..x)end
plays('aim_in_eclipse');plays('prepare_eclipse');plays('ready_eclipse');ck(C.held[lane('ready_eclipse')].policy==LOOP,'ready is a true repeating clip');plays('cancel_eclipse');dt(2000);ck(C.shells==4,'aborted preparation has no cosmetics from a shot')
plays('prepare_eclipse');plays('ready_eclipse');plays('fire_eclipse');plays('cooling_start');dt(431);ck(last()=='cooling_loop' and C.held[lane('cooling_loop')].policy==LOOP,'cooling is a true loop');dt(60);ck(last()=='recover_eclipse' and lane('recover_eclipse')~=lane('cooling_loop'),'overheat does not overwrite post-action recovery');dt(1000);ck(C.shells==5,'eclipse emits one casing during recovery');plays('cooling_end')
for _,x in ipairs({'reload_empty','reload_tactical','reload_eclipse','reload_interrupt','check_magazine','empty_trigger'})do plays(x)end
for _,x in ipairs({'inspect_standard','inspect_diagnostic','inspect_service','inspect_rare'})do
 plays(x);ck(C.hiding,'inspection temporarily hides crosshair');dt(math.ceil(assets[x]*1000)+1);ck(not C.hiding,'inspection restores crosshair '..x)
end
C.baked=false;plays('bipod_deploy');ck(C.held[lane('bipod_deploy')].policy==PLAY_ONCE_HOLD,'folded geometry holds pending opening endpoint');plays('bipod_retract')
C.baked=true;plays('bipod_deploy','bipod_deploy_settle');plays('bipod_retract','bipod_retract_from_supported');trig('bipod_sync');ck(C:isStopped(lane('bipod_deploy_settle')),'late tracking/snapshot silently uses baked pose')
plays('heat_vent_open');ck(C.held[lane('heat_vent_open')].policy==PLAY_ONCE_HOLD,'warm graphic holds above threshold');plays('heat_vent_close');plays('heat_sync_open','heat_vent_held');trig('heat_sync_close');ck(C:isStopped(lane('heat_vent_held')),'silent threshold catch-up');plays('cooling_start');local heldHeat=#C.clips;trig('heat_sync_close');trig('heat_vent_open');ck(#C.clips==heldHeat,'warm edge never displaces forced cooling');plays('cooling_end')
local pre=#C.clips;for _,msg in ipairs({'support_missing','no_ammo','magazine_click','not_ready','mode_locked','not_a_clip'})do trig(msg) end;ck(#C.clips==pre,'UI statuses and unknown IDs never request absent animations')
plays('fire_needle');evt(INPUT_PUT_AWAY);dt(2000);ck(C.shells==5 and has('bolt_needle')==1,'switch-away drops all stale pending local presentation')
C.ammo=0;dt(1);ck(seen.static_bolt_caught,'native empty state adds visible bolt pose');for k in pairs(assets)do end
-- Re-enter a cached native display: an old HOLD must never reappear beneath the current clip.
evt(INPUT_DRAW);plays('draw');dt(1000);plays('mode_needle_to_echo');local modeLane=lane('mode_needle_to_echo')
plays('heat_vent_open');local hotLane=lane('heat_vent_open');trig('bipod_deploy');local legLane=lane('bipod_deploy_settle')
item:exit(C);ck(C:isStopped(modeLane) and C:isStopped(hotLane) and C:isStopped(legLane),'cached display releases all owned hold tracks on model swap')
for _,s in ipairs(active)do if s.exit then s.exit(item,C)end end
active={};item:initialize(C);for _,s in ipairs(item:states())do active[#active+1]=s;if s.entry then s.entry(item,C)end end
dt(1);ck(C:isStopped(modeLane) and C:isStopped(legLane),'returning to old mode cannot double-apply panels or leg poses')
evt(INPUT_DRAW);plays('draw');ck(not item.main_track_states.allow_run_overlay,'full custom draw is not combined with a second run-root pose')
dt(900);plays('reload_empty');ck(item.main_track_states.allow_run_overlay,'body-only reload allows native walking/sprint overlay');dt(5000);ck(not item.main_track_states.allow_run_overlay,'completed action does not leave a sprint permission latch')
plays('inspect_service');plays('aim_in_needle');ck(has('static_idle')>=2 and not C.hiding,'interrupting an inspect eases back through native neutral instead of abruptly dropping both hands')
C.putWindow=.075;evt(INPUT_PUT_AWAY);ck(C.positioned[2]==1 and C.positioned[3] and math.abs(C.adjusted[2]+.075)<.00001 and not C.adjusted[3],'fast native hotbar window uses last 75ms of authored put-away instead of cutting mid-move')
for _,pair in ipairs({{6,'ready_eclipse'},{8,'cooling_loop'}})do
 C.savedPhase=pair[1];for _,a in ipairs(active)do if a.exit then a.exit(item,C)end end
 item:initialize(C);active={};for _,a in ipairs(item:states())do active[#active+1]=a;if a.entry then a.entry(item,C)end end
 ck(last()==pair[2] and C.held[lane(pair[2])].policy==LOOP,'late display resumes steady '..pair[2]..' with no startup cue')
end
local dirs={};for k in pairs(seen)do dirs[#dirs+1]=k end;table.sort(dirs)
return 'PASS ('..#list..' assertions in actual installed LuaJ + TaCZ):\n'..table.concat(list,'\n')..'\n--- OBSERVED '..#dirs..' RESOURCE CLIPS ---\n'..table.concat(dirs,', ')..'\nPARTIAL: instrumented context, not Minecraft renderer or server-side input test.'
