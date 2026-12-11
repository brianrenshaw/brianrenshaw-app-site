#!/usr/bin/env python3
"""Package the Decks build 175 website captures: iPhone Duo, iPhone, iPad and Mac.

Pass the folder of captures and the folder of frames-cli output made from them (`frames frame`, with
`-d "iPhone Duo Inner Landscape"` or `-d "iPhone Duo Outer Portrait"` for the Duo, `-c Silver` for the
iPhone, and `-d "MacBook Pro M5 14" -c Silver` for the Mac). Mac windows are framed from a canvas:
run this script with --canvas first, frame the `mac-*-canvas.png` files it writes, then run it again.
Every image becomes a lossless WebP whose decoded pixels equal its source; records go into
oct06-assets.json.

Usage:
  build_decks_build175_assets.py --raw DIR --canvas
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
p.add_argument('--framed', type=Path)
p.add_argument('--commit')
p.add_argument('--frames-version')
p.add_argument('--canvas', action='store_true', help='only write the Mac screen canvases for frames-cli')
a = p.parse_args()
sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()

# capture stem, site name, simulator, frames-cli device, bezel color, what the screen shows
DUO = 'iPhone Duo (simulator, iOS 27.2)'
PHONE = ('iPhone 18 Pro (simulator, iOS 27.2)', 'iPhone 18 Pro Portrait', 'Silver')
PAD = ('iPad Pro 13-inch M5 (simulator, iOS 27.2)', 'iPad Pro 2024 13 Landscape', None)
MAC = ('Mac (Apple silicon), DecksMac Debug build', 'MacBook Pro M5 14', 'Silver')
SHOTS = [
    ('duo-inner-editor', 'duo-open-editor', DUO, 'iPhone Duo Inner Landscape', 'Night Sky',
     'Inner display, landscape: editor with the Frame tool; Singles & Threes project'),
    ('duo-outer-editor', 'duo-closed-editor', DUO, 'iPhone Duo Outer Portrait', 'Night Sky',
     'Outer display, portrait: editor with the Layout tool; Singles & Pairs project'),
    ('iphone-home', 'phone-home', *PHONE, 'Home: destinations, smart layouts and layouts'),
    ('iphone-threads', 'phone-threads', *PHONE, 'Home with Threads chosen: Panoramas for Threads first'),
    ('iphone-pages', 'phone-pages', *PHONE,
     'Pages step: six photos on five pages; the shared page is selected, with Split Page and Join with Next'),
    ('iphone-layout-groups', 'phone-layout-groups', *PHONE,
     'Pages step of Singles & Pairs with the Layout panel open: summary and Horizontal Pairs'),
    ('iphone-layout-panel', 'phone-layout-panel', *PHONE,
     'The same Layout panel scrolled to Photos Together, Background and Photos per Page'),
    ('iphone-builder', 'phone-builder', *PHONE, 'New Smart Layout previewing six photos on five pages'),
    ('iphone-templates', 'phone-templates', *PHONE, 'Templates tab with a saved Singles & Pairs smart layout'),
    ('iphone-designs', 'phone-designs', *PHONE, 'Home scrolled to Camera Details Designs'),
    ('iphone-details-card', 'phone-details-card', *PHONE,
     'Editor, Camera tool on a Gear Band page: Styles, Placement, Size and Shows'),
    ('iphone-stamp', 'phone-stamp', *PHONE, 'Editor, Stamp tool: styles and the Date, Time, Place and Note lines'),
    ('iphone-stamp-date', 'phone-stamp-date', *PHONE, 'Stamp, Date line: Capture Date, Custom Date and date order'),
    ('ipad-home', 'pad-home', *PAD, 'Home in landscape with the sidebar'),
    ('ipad-threads', 'pad-threads', *PAD, 'Home with Threads chosen: Panoramas for Threads first'),
    ('ipad-details-card', 'pad-details-card', *PAD, 'Editor, Camera tool on a Gear Band page'),
    ('ipad-aura-1-frame', 'pad-aura-1-frame', *PAD, 'Home with Aura Carver chosen: Frame layouts first'),
    ('ipad-aura-3-groups', 'pad-aura-3-groups', *PAD,
     'Aura Carver Smart Layout, five photos on three pages: Vertical Pairs and Horizontal Photos'),
    ('ipad-aura-4-swap-selected', 'pad-aura-4-swap-selected', *PAD, 'The same screen with one photo of a pair selected'),
    ('ipad-aura-5-swapped', 'pad-aura-5-swapped', *PAD, 'The same screen after swapping it with a photo of the other pair'),
    ('mac-home', 'mac-home', *MAC, 'Home window; built-in sample photos only'),
    ('mac-smart-builder', 'mac-smart-builder', *MAC, 'New Smart Layout sheet over Home; built-in sample photos only'),
    ('mac-frame-menu', 'mac-frame-menu', MAC[0], None, None,
     'Settings, Destinations, Add a Photo Frame: the sheet alone, Aura Walden checked'),
]
EXPECTED = {'duo-open-editor': (2853, 2007), 'duo-closed-editor': (1398, 2034), 'phone': (1206, 2622),
            'pad': (2752, 2064), 'mac': (2480, 1704), 'mac-frame-menu': (1040, 1120)}
SCREEN = (3024, 1964)  # MacBook Pro 14-inch; the window sits centered on a neutral screen

if a.canvas:
    for stem, _, _, device, _, _ in SHOTS:
        if stem.startswith('mac-') and device:
            window = Image.open(a.raw / (stem + '.png')).convert('RGBA')
            canvas = Image.new('RGBA', SCREEN, '#e4e3df')
            canvas.alpha_composite(window, ((SCREEN[0] - window.width) // 2, (SCREEN[1] - window.height) // 2))
            canvas.convert('RGB').save(a.raw / (stem + '-canvas.png'))
            print('wrote', stem + '-canvas.png')
    raise SystemExit
assert a.framed and a.commit and a.frames_version, 'pass --framed, --commit and --frames-version'
manifest_path = DEST / 'oct06-assets.json'
manifest = json.loads(manifest_path.read_text())
entries = []


def save(source, name, mode):
    image = Image.open(source).convert(mode)
    target = DEST / name
    image.save(target, 'WEBP', lossless=True, exact=True)
    assert Image.open(target).convert(mode).tobytes() == image.tobytes(), name
    return image, target


for stem, name, simulator, device, color, note in SHOTS:
    mac = stem.startswith('mac-')
    raw = a.raw / (stem + '.png')
    image, target = save(raw, 'build175-%s.webp' % name, 'RGBA' if mac else 'RGB')  # Mac windows keep their corners
    assert image.size == EXPECTED.get(name, EXPECTED.get(name.split('-')[0])), (stem, image.size)
    entries.append(dict(file=target.name, kind='native-screenshot', width=image.width, height=image.height,
                        source=raw.name, sourceSha256=sha(raw), sha256=sha(target), build=175,
                        sourceCommit=a.commit, device=simulator, annotation=note,
                        transformation='lossless WebP; decoded pixels equal the capture'))
    if not device:
        print(target.name, image.size)
        continue
    framed_source = a.framed / (stem + ('-canvas' if mac else '') + '_framed.png')
    framed, framed_target = save(framed_source, 'build175-framed-%s.webp' % name, 'RGBA')
    entry = dict(file=framed_target.name, kind='native-screenshot-device-presentation',
                 width=framed.width, height=framed.height, source=target.name,
                 sourceSha256=sha(framed_source), sha256=sha(framed_target), build=175,
                 sourceCommit=a.commit, framingTool='https://github.com/viticci/frames-cli',
                 framingVersion=a.frames_version, device=device,
                 presentation='Window centered on a neutral %d × %d screen, then the device bezel; no resampling.' % SCREEN
                 if mac else 'Original capture with device bezel and hardware mask; no rotation.')
    if color:
        entry['color'] = color
    entries.append(entry)
    print(target.name, image.size, framed_target.name, framed.size)

files = {entry['file'] for entry in entries}
manifest['images'] = [item for item in manifest['images'] if item['file'] not in files] + entries
manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
print('recorded', len(entries))
