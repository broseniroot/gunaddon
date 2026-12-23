clear @s minecraft:copper_ingot 24
clear @s minecraft:quartz 12
clear @s minecraft:amethyst_shard 8
give @s minecraft:paper{kp047_document:"prototype",display:{Name:"{\"text\": \"Сертификат восстановления 047\", \"italic\": false, \"color\": \"gold\"}",Lore:["{\"text\": \"Повторная поставка НИИ.\", \"italic\": false, \"color\": \"gray\"}"]}} 1
tellraw @s {"text": "Контракт снабжения закрыт.", "color": "green"}
