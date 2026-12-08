#!/usr/bin/env python3
"""Build the Robot Memos website images from the app's screen renders.

The screen renders in docs/robot-memos/screens/*.png (1206 x 2622) are drawn from the real
SwiftUI views with neutral sample memos and no status bar. docs/robot-memos/WebsiteRenderTests.swift
makes them; see site/robot-memos/assets/SOURCES.md. One screen, settings-car-dark, is instead an
iOS Simulator screenshot of the same app and sample data, with the simulator's status bar set to 9:41;
it keeps that status bar. The icon comes from the app repository. Each one gets:

1. A 9:41 status bar, unless the screen is a simulator screenshot that already has one. The glyphs (time, full signal, Wi-Fi, charging battery) are lifted from a
   real iPhone 17 Pro simulator capture already on this site (Valet Notes, status bar overridden
   to 9:41) by separating them from that capture's flat background, then drawn in black on light
   screens and white on dark ones. The battery keeps its green.
2. An iPhone 17 Pro Silver bezel. As build_valetnotes_assets.py does, the screen pixels of the
   Apple Frames bezel already on the Decks site are replaced with the render and every bezel
   pixel is kept. The render is the same pixel size as that screen, so nothing is resampled.

Outputs go to site/robot-memos/assets: framed-<name>.webp (lossless, 1350 x 2760) and
responsive/framed-<name>-<width>.webp at 480 and 960 pixels wide, plus icon.png and
social.png. Records go into screenshots.json.

Usage:
  build_robotmemos_assets.py [--app ~/Projects/apps/memos]
"""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'site/robot-memos/assets'
DECKS = ROOT / 'site/decks/assets'
STATUS_SOURCE = ROOT / 'site/valetnotes/assets/build22-phone-writing.webp'
FRAME, FRAME_SCREEN = 'oct06-framed-phone-camera.webp', 'oct06-phone-camera.webp'
SHOTS = {  # name: dark status bar?
    'home-light': False, 'home-dark': True, 'recording': True, 'detail-dark': True, 'settings-dark': True,
    'settings-car-dark': True, 'deleted-dark': True,
}
CAPTURED = {'settings-car-dark'}  # simulator screenshots with their own 9:41 status bar
STATUS_HEIGHT = 150  # pixels; the renders leave the top 62 points (186 pixels) clear for the status bar
BATTERY_X = 1000     # glyphs right of this are the battery in the status source
ISLAND = (413, 40, 793, 153)  # screen pixels covered by the Dynamic Island pill

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--app', type=Path, default=Path.home() / 'Projects/apps/memos')
a = p.parse_args()
SCREENS = ROOT / 'docs/robot-memos/screens'
sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
entries = []


def status_layers():
    """Glyph coverage (0-255) for the time, signal and Wi-Fi, and an RGBA battery."""
    bar = Image.open(STATUS_SOURCE).convert('RGB').crop((0, 0, 1206, STATUS_HEIGHT))
    bg = bar.getpixel((600, 20))
    bg_lum = sum(bg) / 3
    glyphs = Image.new('L', bar.size, 0)
    battery = Image.new('RGBA', bar.size, (0, 0, 0, 0))
    green = None
    gp, bp = glyphs.load(), battery.load()
    src = bar.load()
    # The battery body's most saturated pixel is its solid green.
    for y in range(bar.height):
        for x in range(BATTERY_X, bar.width):
            r, g, b = src[x, y]
            if g - r > 100 and (green is None or g - r > green[1] - green[0]):
                green = (r, g, b)
    dist = lambda c, d: sum((c[i] - d[i]) ** 2 for i in range(3)) ** .5
    for y in range(bar.height):
        for x in range(bar.width):
            px = src[x, y]
            if x < BATTERY_X:  # black glyphs over the flat background
                gp[x, y] = max(0, min(255, round(255 * (1 - (sum(px) / 3) / bg_lum))))
            elif px != bg:
                alpha = min(1, dist(px, bg) / dist(green, bg))
                color = px if alpha >= .98 else green  # solid interior keeps its pixels; edges are un-mixed
                bp[x, y] = (*color, round(255 * alpha))
    return glyphs, battery


def add_status_bar(screen, dark, glyphs, battery, captured=False):
    out = screen.convert('RGBA')
    if not captured:
        ink = Image.new('RGBA', glyphs.size, (255, 255, 255, 255) if dark else (0, 0, 0, 255))
        out.paste(ink, (0, 0), glyphs)
        out.alpha_composite(battery, (0, 0))
    # iOS draws the Dynamic Island as one black pill over the two hardware cutouts in the bezel
    # (measured at x 417-789, y 43-150 on this screen). Without it a light screen shows between them.
    ImageDraw.Draw(out).rounded_rectangle(ISLAND, radius=(ISLAND[3] - ISLAND[1]) // 2, fill=(0, 0, 0, 255))
    return out.convert('RGB')


def save(image, path, lossless=True):
    if lossless:
        image.save(path, 'WEBP', lossless=True, exact=True)
        assert Image.open(path).convert(image.mode).tobytes() == image.tobytes(), path
    else:
        image.save(path, 'WEBP', quality=90, method=6)
    return path


def reframe(image):
    framed = Image.open(DECKS / FRAME).convert('RGBA')
    old = Image.open(DECKS / FRAME_SCREEN).convert('RGBA')
    assert old.size == image.size, (old.size, image.size)
    cx, cy = (framed.width - old.width) // 2, (framed.height - old.height) // 2

    def matches(offset):
        crop = framed.crop((offset[0], offset[1], offset[0] + old.width, offset[1] + old.height)).convert('RGB')
        return ImageChops.difference(crop, old.convert('RGB')).convert('L').histogram()[0]
    ox, oy = max(((x, y) for x in range(cx - 3, cx + 4) for y in range(cy - 3, cy + 4)), key=matches)
    region = framed.crop((ox, oy, ox + old.width, oy + old.height))
    diff = ImageChops.difference(region.convert('RGB'), old.convert('RGB')).convert('L')
    mask = ImageChops.multiply(diff.point(lambda v: 255 if v == 0 else 0),
                               region.getchannel('A').point(lambda v: 255 if v == 255 else 0))
    share = sum(mask.histogram()[255:]) / (old.width * old.height)
    assert share > 0.9, share
    region.paste(image.convert('RGBA'), (0, 0), mask)
    framed.paste(region, (ox, oy))
    return framed, share


DEST.mkdir(parents=True, exist_ok=True)
(DEST / 'responsive').mkdir(exist_ok=True)
glyphs, battery = status_layers()
for name, dark in SHOTS.items():
    source = SCREENS / (name + '.png')
    captured = name in CAPTURED
    screen = add_status_bar(Image.open(source).convert('RGB'), dark, glyphs, battery, captured)
    framed, share = reframe(screen)
    target = save(framed, DEST / ('framed-%s.webp' % name))
    variants = []
    for w in (480, 960):
        small = framed.resize((w, round(framed.height * w / framed.width)), Image.Resampling.LANCZOS)
        variants.append(save(small, DEST / 'responsive' / ('framed-%s-%d.webp' % (name, w)), lossless=False).name)
    entries.append(dict(file=target.name, width=framed.width, height=framed.height, sha256=sha(target),
                        source='docs/robot-memos/screens/%s.png' % name, sourceSha256=sha(source),
                        statusBar=('the simulator\'s own, overridden to 9:41 with simctl status_bar' if captured else
                                   '9:41 glyphs from %s, drawn %s' % (STATUS_SOURCE.relative_to(ROOT), 'white' if dark else 'black')),
                        frameBase='decks/assets/' + FRAME, frameBaseSha256=sha(DECKS / FRAME),
                        presentation='Apple Frames iPhone 17 Pro Silver bezel; the screen pixels that matched %s exactly '
                                     '(%.1f%% of the screen) were replaced; bezel pixels kept; no resampling.' % (FRAME_SCREEN, share * 100),
                        responsive=variants))
    print(target.name, framed.size, '%.4f' % share)

icon = a.app / 'marketing/icon-1024.png'
Image.open(icon).convert('RGB').resize((256, 256), Image.Resampling.LANCZOS).save(DEST / 'icon.png', optimize=True)

# Share image, 1200 x 630: name and one plain line on black with a faint red glow, three framed phones.
W, H = 1200, 630
social = Image.new('RGB', (W, H), (8, 8, 9))
glow = Image.new('L', (W, H), 0)
ImageDraw.Draw(glow).ellipse((-220, -260, 560, 420), fill=70)
social = Image.composite(Image.new('RGB', (W, H), (120, 22, 20)), social, glow.filter(ImageFilter.GaussianBlur(140)))
social = social.convert('RGBA')
for name, x, y, w in [('home-dark', 492, 118, 262), ('recording', 712, 64, 272), ('detail-dark', 930, 118, 262)]:
    art = Image.open(DEST / ('framed-%s.webp' % name)).convert('RGBA')
    art = art.resize((w, round(art.height * w / art.width)), Image.Resampling.LANCZOS)
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 170), (x, y + 18), art.getchannel('A'))
    social.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(20)))
    social.alpha_composite(art, (x, y))
mask = Image.new('L', (96, 96), 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, 95, 95), radius=22, fill=255)
social.paste(Image.open(icon).convert('RGB').resize((96, 96), Image.Resampling.LANCZOS), (60, 110), mask)
draw = ImageDraw.Draw(social)
font = '/System/Library/Fonts/HelveticaNeue.ttc'
draw.text((58, 240), 'Robot Memos', font=ImageFont.truetype(font, 64, index=0), fill=(255, 255, 255))
for i, line in enumerate(['A simple voice memo app', 'for iPhone that sends your', 'memos to the apps where', 'you do your work.']):
    draw.text((60, 334 + i * 38), line, font=ImageFont.truetype(font, 27, index=7), fill=(200, 200, 206))
social.convert('RGB').save(DEST / 'social.png', optimize=True)

(DEST / 'screenshots.json').write_text(json.dumps(dict(images=entries), indent=2) + '\n')
