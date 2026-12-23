scoreboard players set @s kp047_contract 0
execute unless entity @s[advancements={kordon_precision:eclipse/meridian=true}] run tellraw @s {"text": "Сначала закончи соответствующую главу экспедиции!", "color": "red"}
execute if entity @s[advancements={kordon_precision:eclipse/meridian=true}] run function kordon_precision:eclipse/check_prototype
