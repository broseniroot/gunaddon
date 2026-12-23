"""Rebuild cosmetic 320x320 RGBA decals locally. Usage: python render_assets.py. Needs Pillow and Inkscape on PATH."""
from pathlib import Path
from PIL import Image,ImageFilter
import subprocess,tempfile
P=Path(__file__).resolve().parent
for sp in sorted((P/'masters').glob('*.svg')):
 with tempfile.TemporaryDirectory()as t:
  out=Path(t)/'big.png'
  subprocess.run(['inkscape',str(sp),'--export-filename='+str(out),'--export-width=1280','--export-height=1280'],check=True)
  top=Image.open(out).convert('RGBA');pad=top.getchannel('A').filter(ImageFilter.MaxFilter(3)).point(lambda p: round(p*.48))
  shade=Image.new('RGBA',top.size,(13,22,31,0));shade.putalpha(pad);shade.alpha_composite(top)
  shade.resize((320,320),Image.Resampling.LANCZOS).save(sp.with_suffix('.png'),optimize=True)
