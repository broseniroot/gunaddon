from pathlib import Path
import hashlib
root=Path(__file__).resolve().parent
files=[('Film-1080p.part01', 6000000, 'efa45e9da455929fe65757ed4a12a82439aad502730c7bac014ba232264e8beb'), ('Film-1080p.part02', 6000000, '3b2c6c2443fb6eb0c4a0bd54d3aa8957306fbc1ab8f20b6d420f9a2cb07f33f0'), ('Film-1080p.part03', 6000000, 'ff4871f0c2b168cbb61f981ef4b979b0f4e0fa017886950ae4b92c39fc2747d5'), ('Film-1080p.part04', 6000000, 'b7b8e6ddc30bd629817bf517254e33650786a80fba8878eb9be5dbd5e25a5279'), ('Film-1080p.part05', 5854635, 'd69c8c4db508aa92296e4d230dd8968e675f0fc1b7abd3f9567ac55ac7fae3cd')]
data=[]
for name,size,expected in files:
    block=(root/name).read_bytes()
    if len(block)!=size or hashlib.sha256(block).hexdigest()!=expected: raise SystemExit(f"Bad or incomplete download: {name}")
    data.append(block)
out=root/'Polaris-FX21-All-Animations.mp4'
joined=b''.join(data)
if hashlib.sha256(joined).hexdigest()!='97f0a9a6645af369a90f8eaf3adb0f93d5b7423c507ee3ea79a4c66fb1b822a4': raise SystemExit('Hash mismatch')
if out.exists():
    if out.read_bytes()!=joined: raise SystemExit(f"Will not overwrite existing file: {out}")
else:
    out.write_bytes(joined)
print(out.name, len(joined), hashlib.sha256(joined).hexdigest())
