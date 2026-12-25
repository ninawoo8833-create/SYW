"""Build light DM packs from published WebP artwork. Requires ImageMagick 6."""
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
bank, _ = json.JSONDecoder().raw_decode((root / 'index.html').read_text().split('const bank=', 1)[1])
directory = root / 'assets/mart/browse'
target = directory / 'compact'
target.mkdir(exist_ok=True)
for name in ('dm0','dm1','item2','item3','item4','item5','dm6','dm7','dm8'):
    pack = (directory / (name + '.bin')).read_bytes()
    entries = sorted(v[1:] for k, v in bank.items() if k != 'layout' and v[0] == name)
    offset, size, mime = entries[0]
    assert offset == 0 and mime == 'image/webp' and entries[-1][0]+entries[-1][1] == len(pack)
    art = subprocess.check_output(['convert','webp:-','-resize','1180x900','-quality','83','webp:-'], input=pack[:size])
    # Only the first image changes length. Preserve ticket and panel sprites byte-for-byte.
    output = art + pack[size:]
    assert len(output) < len(pack)
    (target / (name + '.bin')).write_bytes(output)
    print(name, len(pack), len(output))

# Keep full pixel dimensions for the detail crop and zoom modes.
for group in ('video-automation','visual-presets'):
    for source in sorted((root / 'assets/projects' / group).glob('*.png')):
        out = target / (group + '-' + source.stem + '.webp')
        subprocess.run(['convert',str(source),'-quality','92',str(out)],check=True)
        print(out.name, source.stat().st_size, out.stat().st_size)
