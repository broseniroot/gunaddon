"""Rebuild cosmetic 160x160 RGBA decals locally. Usage: python render_assets.py. Needs Pillow and Inkscape on PATH."""
from pathlib import Path
from PIL import Image,ImageFilter
import subprocess,tempfile
P=Path(__file__).resolve().parent
for sp in sorted((P/'masters').glob('*.svg')):
 with tempfile.TemporaryDirectory()as t:
  out=Path(t)/'big.png'
  subprocess.run(['inkscape',str(sp),'--export-filename='+str(out),'--export-width=960','--export-height=960'],check=True)
  top=Image.open(out).convert('RGBA');pad=top.getchannel('A').filter(ImageFilter.MaxFilter(9)).point(lambda p: round(p*.83))
  shade=Image.new('RGBA',top.size,(22,30,34,0));shade.putalpha(pad);shade.alpha_composite(top)
  shade.resize((160,160),Image.Resampling.LANCZOS).save(sp.with_suffix('.png'),optimize=True)
