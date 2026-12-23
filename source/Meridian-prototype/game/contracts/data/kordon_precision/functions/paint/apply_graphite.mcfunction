execute if entity @s[nbt={SelectedItem:{tag:{AttachmentSCOPE:{tag:{AttachmentId:"kordon_precision:sever24_taiga"}}}}}] run item modify entity @s weapon.mainhand kordon_precision:scope_graphite
execute if entity @s[nbt={SelectedItem:{tag:{AttachmentSCOPE:{tag:{AttachmentId:"kordon_precision:sever24_night"}}}}}] run item modify entity @s weapon.mainhand kordon_precision:scope_graphite
item modify entity @s weapon.mainhand kordon_precision:paint_graphite
clear @s minecraft:black_dye 1
tellraw @s {"text": "Покрытие: графит.", "color": "aqua"}
