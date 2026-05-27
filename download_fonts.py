#!/usr/bin/env python3
"""
Download Inter + Lora (latin subset only) from Google Fonts for local use.
Run once from the notetab-extension/ folder:
    python download_fonts.py

Creates:
    fonts/           - woff2 font files
    fonts.css        - @font-face declarations pointing to local files
"""
import os, re, urllib.request

DIR      = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(DIR, 'fonts')
os.makedirs(FONT_DIR, exist_ok=True)

# Chrome UA so Google returns woff2 format
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
      'AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0.0.0 Safari/537.36')

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read()

GOOGLE_URLS = [
    'https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600&display=swap',
    'https://fonts.googleapis.com/css2?family=Crimson+Pro:ital,wght@0,400;0,600;1,400&display=swap',
]

def keep_latin(css):
    """Filter @font-face blocks to latin subset only (U+0000 range)."""
    blocks = re.split(r'(?=/\*)', css)
    out = []
    for block in blocks:
        # Keep the block if it has no unicode-range (whole font) or is latin
        if 'unicode-range' not in block or 'U+0000' in block:
            out.append(block)
    return '\n'.join(out)

all_css = ''
counter = 0

for url in GOOGLE_URLS:
    print(f'Fetching {url.split("family=")[1].split("&")[0]} ...')
    css = fetch(url).decode('utf-8')
    css = keep_latin(css)

    for match in re.finditer(r'url\((https://fonts\.gstatic\.com/[^)]+\.woff2)\)', css):
        woff2_url = match.group(1)
        data      = fetch(woff2_url)
        fname     = f'f{counter}.woff2'
        with open(os.path.join(FONT_DIR, fname), 'wb') as f:
            f.write(data)
        css = css.replace(woff2_url, f'fonts/{fname}')
        print(f'  fonts/{fname}  ({len(data) // 1024} KB)')
        counter += 1

    all_css += css + '\n'

with open(os.path.join(DIR, 'fonts.css'), 'w', encoding='utf-8') as f:
    f.write(all_css)

print(f'\nDone — {counter} font files, fonts.css written.')
