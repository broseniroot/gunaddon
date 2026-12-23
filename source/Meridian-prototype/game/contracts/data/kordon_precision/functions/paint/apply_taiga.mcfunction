execute if entity @s[nbt={SelectedItem:{tag:{AttachmentSCOPE:{tag:{AttachmentId:"kordon_precision:sever24"}}}}}] run item modify entity @s weapon.mainhand kordon_precision:scope_taiga
execute if entity @s[nbt={SelectedItem:{tag:{AttachmentSCOPE:{tag:{AttachmentId:"kordon_precision:sever24_night"}}}}}] run item modify entity @s weapon.mainhand kordon_precision:scope_taiga
item modify entity @s weapon.mainhand kordon_precision:paint_taiga
clear @s minecraft:green_dye 1
tellraw @s {"text": "Покрытие: тайга.", "color": "aqua"}
