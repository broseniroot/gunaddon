execute if entity @s[nbt={SelectedItem:{tag:{AttachmentSCOPE:{tag:{AttachmentId:"kordon_precision:sever24"}}}}}] run item modify entity @s weapon.mainhand kordon_precision:scope_night
execute if entity @s[nbt={SelectedItem:{tag:{AttachmentSCOPE:{tag:{AttachmentId:"kordon_precision:sever24_taiga"}}}}}] run item modify entity @s weapon.mainhand kordon_precision:scope_night
item modify entity @s weapon.mainhand kordon_precision:paint_night
clear @s minecraft:light_blue_dye 1
tellraw @s {"text": "Покрытие: полярная ночь.", "color": "aqua"}
