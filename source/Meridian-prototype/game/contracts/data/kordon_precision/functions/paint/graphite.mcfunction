execute unless entity @s[nbt={SelectedItem:{tag:{GunDisplayId:"kordon_precision:polaris_display"}}}] if data entity @s SelectedItem.tag.GunDisplayId run function kordon_precision:paint/apply_graphite
advancement revoke @s only kordon_precision:paint/graphite
