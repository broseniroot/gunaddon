execute store result score @s kp047_ct0 run clear @s minecraft:copper_ingot 0
execute store result score @s kp047_ct1 run clear @s minecraft:quartz 0
execute store result score @s kp047_ct2 run clear @s minecraft:amethyst_shard 0
execute if entity @s[scores={kp047_ct0=24..,kp047_ct1=12..,kp047_ct2=8..}] run function kordon_precision:eclipse/exchange_prototype
execute unless entity @s[scores={kp047_ct0=24..,kp047_ct1=12..,kp047_ct2=8..}] run tellraw @s {"text": "Недостаточно материалов: copper_ingot ×24, quartz ×12, amethyst_shard ×8", "color": "yellow"}
