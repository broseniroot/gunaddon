-- Only kordon_precision:polaris registers this native TaCZ item callback.
-- Some 1.2 hotfix combinations record Unix time but read TaCZ's short animation clock.
-- Convert once per anomalous cycle; leave healthy clocks and all other items alone.
local M={}
function M.tick_bolt(api)
    local elapsed=api:getBoltTime()
    if elapsed < -60000 then
        local wall=api:getRealSystemTimestamp()
        local clock=api:getCurrentTimestamp()
        if wall-clock>86400000 then
            api:adjustBoltTime(wall-clock)
            elapsed=api:getBoltTime()
        end
    end
    local duration=api:getScriptParams().kp_cycle_ms
    if duration==nil then duration=1150 end
    if elapsed<duration then return true end
    if not api:hasAmmoInBarrel() then
        local moved
        if api:useInventoryAmmo() then moved=api:consumeAmmoFromPlayer(1)
        else moved=api:removeAmmoFromMagazine(1) end
        if moved==1 then api:setAmmoInBarrel(true) end
    end
    return false
end
return M
