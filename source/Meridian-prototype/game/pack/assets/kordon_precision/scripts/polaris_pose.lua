-- Original optional model layer. TaCZ remains the sole owner of shots, reloads and magazine NBT.
local manual = require("tacz_manual_action_state_machine")
local pose = {}
function pose.entry(m, c)
    m.kp_supported = false
    m.kp_next_sample = 0
end
function pose.update(m, c)
    if c:getStateMachineParams().kp_animate_bipod == false then return end
    local now = c:getCurrentTimestamp()
    if now < m.kp_next_sample then return end
    m.kp_next_sample = now + 100
    local supported = c:isCrawl() and c:isOnGround() and c:isAiming() and not c:isInputLeft() and not c:isInputRight() and not c:isInputUp() and not c:isInputDown()
    if supported ~= m.kp_supported then
        m.kp_supported = supported
        local track = c:getTrack(manual.STATIC_TRACK_LINE, manual.PARALLEL_TRACK_3)
        if supported then
            c:runAnimation("bipod_deploy", track, false, PLAY_ONCE_HOLD, 0.10)
        else
            c:runAnimation("bipod_fold", track, false, PLAY_ONCE_STOP, 0.10)
        end
    end
end
-- Optional local-only gestures injected by the companion; no input bindings or ammo NBT.
function pose.transition(m,c,input)
    if input == "kordon_precision_zoom_step" then
        c:runAnimation("zoom_step",c:getTrack(manual.STATIC_TRACK_LINE,manual.PARALLEL_TRACK_4),false,PLAY_ONCE_STOP,0.04)
    elseif input == "kordon_precision_breath_hold" then
        c:runAnimation("breath_hold",c:getTrack(manual.STATIC_TRACK_LINE,manual.PARALLEL_TRACK_5),false,PLAY_ONCE_STOP,0.10)
    end
end
local M = setmetatable({}, {__index = manual})
function M:states()
    local list = manual.states(self)
    list[#list+1] = pose
    return list
end
return M
