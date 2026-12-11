#!/usr/bin/env python3
"""Package the Decks build 175 iPhone Duo website captures.

Pass the folder of simulator screenshots and the folder of frames-cli output made from them
(`frames frame -d "iPhone Duo Inner Landscape"` and `-d "iPhone Duo Outer Portrait"`). Every image
becomes a lossless WebP whose decoded pixels equal its source; records go into oct06-assets.json.

Usage:
  build_decks_build175_assets.py --raw DIR --framed DIR --commit SHA --frames-version "frames v1.6.1"
"""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'site/decks/assets'
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--raw', required=True, type=Path)
p.add_argument('--framed', required=True, type=Path)
p.add_argument('--commit', required=True)
p.add_argument('--frames-version', required=True)
a = p.parse_args()
sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
manifest_path = DEST / 'oct06-assets.json'
manifest = json.loads(manifest_path.read_text())
entries = []
# capture stem, site slug, pixel size, frames-cli device, what the screen shows
SHOTS = [
    ('duo-inner-editor', 'open-editor', (2853, 2007), 'iPhone Duo Inner Landscape',
     'Inner display, landscape: editor with the Frame tool; Singles & Threes project'),
    ('duo-outer-editor', 'closed-editor', (1398, 2034), 'iPhone Duo Outer Portrait',
     'Outer display, portrait: editor with the Layout tool; Singles & Pairs project'),
]


def save(source, name, mode):
    image = Image.open(source).convert(mode)
    target = DEST / name
    image.save(target, 'WEBP', lossless=True, exact=True)
    assert Image.open(target).convert(mode).tobytes() == image.tobytes(), name
    return image, target


for stem, slug, size, device, note in SHOTS:
    raw = a.raw / (stem + '.png')
    image, target = save(raw, 'build175-duo-%s.webp' % slug, 'RGB')
    assert image.size == size, (stem, image.size)
    entries.append(dict(file=target.name, kind='native-screenshot', width=image.width, height=image.height,
                        source=raw.name, sourceSha256=sha(raw), sha256=sha(target), build=175,
                        sourceCommit=a.commit, device='iPhone Duo (simulator, iOS 27.2)', annotation=note,
                        transformation='lossless WebP; decoded pixels equal the capture'))
    framed_source = a.framed / (stem + '_framed.png')
    framed, framed_target = save(framed_source, 'build175-framed-duo-%s.webp' % slug, 'RGBA')
    entries.append(dict(file=framed_target.name, kind='native-screenshot-device-presentation',
                        width=framed.width, height=framed.height, source=target.name,
                        sourceSha256=sha(framed_source), sha256=sha(framed_target), build=175,
                        sourceCommit=a.commit, framingTool='https://github.com/viticci/frames-cli',
                        framingVersion=a.frames_version, device=device, color='Night Sky',
                        presentation='Original capture with device bezel and hardware mask; no rotation.'))
    print(target.name, image.size, framed_target.name, framed.size)

files = {entry['file'] for entry in entries}
manifest['images'] = [item for item in manifest['images'] if item['file'] not in files] + entries
manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
print('recorded', len(entries))
