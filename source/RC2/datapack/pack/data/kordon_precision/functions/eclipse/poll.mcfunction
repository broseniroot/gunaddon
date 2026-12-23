scoreboard players enable @a kp047_contract
execute as @a[scores={kp047_contract=1}] run function kordon_precision:eclipse/contract_prototype
execute as @a[scores={kp047_contract=2}] run function kordon_precision:eclipse/contract_eclipse
scoreboard players set @a[scores={kp047_contract=..-1}] kp047_contract 0
scoreboard players set @a[scores={kp047_contract=3..}] kp047_contract 0
schedule function kordon_precision:eclipse/poll 1s replace
