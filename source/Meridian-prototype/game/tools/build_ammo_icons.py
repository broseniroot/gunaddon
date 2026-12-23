#!/usr/bin/env python3
"""Recreate the original Aurora pixel art. Pillow is needed only for this source tool, not gameplay."""
import json
from PIL import Image
from pathlib import Path
p=Path(__file__).resolve().parents[1]; dst=p/'pack/assets/kordon_precision/textures/ammo';dst.mkdir(parents=True,exist_ok=True)
for name, rec in json.loads((p/'originals/ammo-pixel-sheets.json').read_text()).items():
 rows=rec['rows'];pal=[tuple(v) for v in rec['palette']];indices='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz$~'
 out=Image.new('RGBA',(len(rows[0]),len(rows)));out.putdata([pal[indices.index(c)] for row in rows for c in row]);out.save(dst/(name+'.png'))
