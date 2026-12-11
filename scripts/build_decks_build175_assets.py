#!/usr/bin/env python3
"""Package the Decks build 175 website captures: iPhone Duo, iPhone and iPad.

Pass the folder of simulator screenshots and the folder of frames-cli output made from them
(`frames frame`, with `-d "iPhone Duo Inner Landscape"` or `-d "iPhone Duo Outer Portrait"` for the
Duo and `-c Silver` for the iPhone). Every image becomes a lossless WebP whose decoded pixels equal
its source; records go into oct06-assets.json.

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
# capture stem, site name, simulator, frames-cli device, bezel color, what the screen shows
DUO = 'iPhone Duo (simulator, iOS 27.2)'
PHONE = ('iPhone 18 Pro (simulator, iOS 27.2)', 'iPhone 18 Pro Portrait', 'Silver')
PAD = ('iPad Pro 13-inch M5 (simulator, iOS 27.2)', 'iPad Pro 2024 13 Landscape', None)
SHOTS = [
    ('duo-inner-editor', 'duo-open-editor', DUO, 'iPhone Duo Inner Landscape', 'Night Sky',
     'Inner display, landscape: editor with the Frame tool; Singles & Threes project'),
    ('duo-outer-editor', 'duo-closed-editor', DUO, 'iPhone Duo Outer Portrait', 'Night Sky',
     'Outer display, portrait: editor with the Layout tool; Singles & Pairs project'),
    ('iphone-home', 'phone-home', *PHONE, 'Home: destinations, smart layouts and layouts'),
    ('iphone-layout-groups', 'phone-layout-groups', *PHONE,
     'Pages step of Singles & Pairs with the Layout panel open: summary and Horizontal Pairs'),
    ('iphone-builder', 'phone-builder', *PHONE, 'New Smart Layout previewing six photos on five pages'),
    ('iphone-details-card', 'phone-details-card', *PHONE,
     'Editor, Camera tool: Camera Details on, Styles and Placement, Under chosen for the first photo'),
    ('iphone-designs', 'phone-designs', *PHONE, 'Home scrolled to Camera Details Designs'),
    ('iphone-stamp', 'phone-stamp', *PHONE, 'Editor, Stamp tool: styles and the Date, Time and Place lines'),
    ('iphone-stamp-date', 'phone-stamp-date', *PHONE, 'Stamp, Date line: Capture Date, Custom Date and date order'),
    ('iphone-pages', 'phone-pages', *PHONE, 'Pages step: six photos on five pages'),
    ('iphone-templates', 'phone-templates', *PHONE, 'Templates tab with a saved Singles & Pairs smart layout'),
    ('ipad-home', 'pad-home', *PAD, 'Home in landscape with the sidebar'),
    ('ipad-frame', 'pad-editor', *PAD, 'Editor in landscape with the Frame tool; Singles & Pairs project'),
]
EXPECTED = {'duo-open-editor': (2853, 2007), 'duo-closed-editor': (1398, 2034), 'phone': (1206, 2622), 'pad': (2752, 2064)}


def save(source, name, mode):
    image = Image.open(source).convert(mode)
    target = DEST / name
    image.save(target, 'WEBP', lossless=True, exact=True)
    assert Image.open(target).convert(mode).tobytes() == image.tobytes(), name
    return image, target


for stem, name, simulator, device, color, note in SHOTS:
    raw = a.raw / (stem + '.png')
    image, target = save(raw, 'build175-%s.webp' % name, 'RGB')
    assert image.size == EXPECTED.get(name, EXPECTED.get(name.split('-')[0])), (stem, image.size)
    entries.append(dict(file=target.name, kind='native-screenshot', width=image.width, height=image.height,
                        source=raw.name, sourceSha256=sha(raw), sha256=sha(target), build=175,
                        sourceCommit=a.commit, device=simulator, annotation=note,
                        transformation='lossless WebP; decoded pixels equal the capture'))
    framed_source = a.framed / (stem + '_framed.png')
    framed, framed_target = save(framed_source, 'build175-framed-%s.webp' % name, 'RGBA')
    entry = dict(file=framed_target.name, kind='native-screenshot-device-presentation',
                 width=framed.width, height=framed.height, source=target.name,
                 sourceSha256=sha(framed_source), sha256=sha(framed_target), build=175,
                 sourceCommit=a.commit, framingTool='https://github.com/viticci/frames-cli',
                 framingVersion=a.frames_version, device=device,
                 presentation='Original capture with device bezel and hardware mask; no rotation.')
    if color:
        entry['color'] = color
    entries.append(entry)
    print(target.name, image.size, framed_target.name, framed.size)

files = {entry['file'] for entry in entries}
manifest['images'] = [item for item in manifest['images'] if item['file'] not in files] + entries
manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
print('recorded', len(entries))
