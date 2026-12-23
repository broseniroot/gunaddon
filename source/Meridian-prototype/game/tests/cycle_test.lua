-- Test only in-game item state and two supplied clocks; no external game data or behavior is reproduced.
local M=assert(loadfile(arg[1]))()
local N=0
local function ok(v,s) assert(v,s);N=N+1;print('PASS '..s) end
local function mock(extras,mag,inventory)
 local a={clock=100711,wall=1797914432000,mag=mag,inv=4,chamber=false,changes=0,inventory=inventory}
 a.stamp=extras and a.wall or a.clock
 function a:getBoltTime()return self.clock-self.stamp end
 function a:getRealSystemTimestamp()return self.wall end
 function a:getCurrentTimestamp()return self.clock end
 function a:adjustBoltTime(delta)self.stamp=self.stamp-delta;self.changes=self.changes+1 end
 function a:getScriptParams()return {kp_cycle_ms=1150}end
 function a:useInventoryAmmo()return self.inventory end
 function a:consumeAmmoFromPlayer(n)if self.inv<n then return 0 end; self.inv=self.inv-n;return n end
 function a:removeAmmoFromMagazine(n)if self.mag<n then return 0 end; self.mag=self.mag-n;return n end
 function a:hasAmmoInBarrel()return self.chamber end
 function a:setAmmoInBarrel(v)self.chamber=v end
 function a:step(n)self.clock=self.clock+n;self.wall=self.wall+n;return M.tick_bolt(self)end
 return a
end
for _,extras in ipairs({false,true})do
 local a=mock(extras,5,false)
 ok(a:step(50) and a.changes==(extras and 1 or 0),'clock-specific single conversion '..tostring(extras))
 ok(a:step(1099) and not a.chamber and a.mag==5,'holds until authored duration '..tostring(extras))
 ok(not a:step(1) and a.chamber and a.mag==4,'one cell moved at 1150 ms '..tostring(extras))
 ok(not a:step(50) and a.chamber and a.mag==4 and a.changes==(extras and 1 or 0),'additional callback never duplicates '..tostring(extras))
end
local empty=mock(true,0,false);ok(not empty:step(1250) and not empty.chamber,'empty source never invents a round')
local inv=mock(true,0,true);ok(not inv:step(1200) and inv.chamber and inv.inv==3,'native inventory-ammo path consumes exactly one')
print('ok '..N)
