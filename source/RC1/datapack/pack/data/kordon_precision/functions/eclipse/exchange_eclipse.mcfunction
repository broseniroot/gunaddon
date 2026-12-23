clear @s minecraft:amethyst_shard 16
clear @s minecraft:obsidian 4
clear @s minecraft:echo_shard 1
give @s minecraft:paper{kp047_document:"eclipse_recipe",display:{Name:"{\"text\": \"Штамп «Затмение»\", \"italic\": false, \"color\": \"gold\"}",Lore:["{\"text\": \"Допуск к партии редких игровых патронов.\", \"italic\": false, \"color\": \"gray\"}"]}} 1
tellraw @s {"text": "Контракт снабжения закрыт.", "color": "green"}
