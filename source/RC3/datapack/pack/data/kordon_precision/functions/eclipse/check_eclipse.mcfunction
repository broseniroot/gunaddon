execute store result score @s kp047_ct0 run clear @s minecraft:amethyst_shard 0
execute store result score @s kp047_ct1 run clear @s minecraft:obsidian 0
execute store result score @s kp047_ct2 run clear @s minecraft:echo_shard 0
execute if entity @s[scores={kp047_ct0=16..,kp047_ct1=4..,kp047_ct2=1..}] run function kordon_precision:eclipse/exchange_eclipse
execute unless entity @s[scores={kp047_ct0=16..,kp047_ct1=4..,kp047_ct2=1..}] run tellraw @s {"text": "Недостаточно материалов: amethyst_shard ×16, obsidian ×4, echo_shard ×1", "color": "yellow"}
