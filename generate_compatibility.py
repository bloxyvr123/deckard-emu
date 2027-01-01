#!/usr/bin/env python3
"""Generate the standalone game compatibility page.

Run: python generate_compatibility.py
Dependencies: standard library only.
"""
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'games.json'
OUTPUT = HERE / 'STANDALONE_COMPATIBILITY.md'
STEAM_DOC_ICONS = 'https://cdn.steamstatic.com/steamcommunity/public/images/steamworks_docs/english/'
BADGES = {
    'verified': ('Verified', 'verified_50.png', 'Plays well.'),
    'playable': ('Playable', 'playable_50_1.png', 'Works, with slowdowns or other problems.'),
    'unsupported': ('Unsupported', 'unsupported_50.png', 'Does not start, or cannot be played.'),
    'unknown': ('Unknown', 'unknown_50_1.png', 'Partly tested.'),
}

def steam_name(appid, fallback):
    """Get the public Steam name; gracefully fall back when Steam is unavailable."""
    url = 'https://store.steampowered.com/api/appdetails?' + urlencode({'appids': appid, 'l': 'english'})
    try:
        request = Request(url, headers={'User-Agent': 'StearlightOSCompatibility/1.0'})
        with urlopen(request, timeout=8) as response:
            payload = json.load(response)
        item = payload.get(str(appid), {})
        if item.get('success'):
            name = item.get('data', {}).get('name')
            if name:
                return name
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return fallback or f'Steam App {appid}'

def escape_cell(value):
    return str(value).replace('|', '&#124;').replace('\n', ' ').strip()

def main():
    games = json.loads(SOURCE.read_text(encoding='utf-8'))
    groups = {status: [] for status in BADGES}
    for game in games:
        status = game['status'].lower()
        if status not in BADGES:
            raise ValueError(f"Unknown status {status!r} for app {game['appid']}")
        groups[status].append(game)
    lines = [
        '# Game compatibility',
        '',
        'Games tested on the headset itself, not streamed from a PC. Results are from',
        '[Stearlight OS](https://github.com/amichyrpi/stearlight), mostly on Quest 2, unless a note says otherwise.',
        'A game that is missing here has not been tested.',
        '',
        ' · '.join(f'**{len(groups[status])}** {label.lower()}' for status, (label, _, _) in BADGES.items() if groups[status]),
        '',
    ]
    for status, (label, icon, meaning) in BADGES.items():
        if not groups[status]:
            continue
        lines += [
            f'## <img src="{STEAM_DOC_ICONS}{icon}" alt="" height="24"> {label}',
            '',
            meaning,
            '',
            '| | Game | Notes |',
            '| :--- | :--- | :--- |',
        ]
        for game in groups[status]:
            appid = int(game['appid'])
            name = escape_cell(steam_name(appid, game.get('name', '')))
            notes = escape_cell(game.get('notes', ''))
            store_url = f'https://store.steampowered.com/app/{appid}/'
            cover_url = game.get('artwork_url') or f'https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/{appid}/library_600x900.jpg'
            lines.append(f'| <img src="{cover_url}" alt="{name} cover" width="62"> | [{name}]({store_url}) | {notes} |')
        lines.append('')
    lines += [
        '## Add a game',
        '',
        'See [Contributing](CONTRIBUTING.md#add-a-game-to-the-list). This page is generated from',
        '`games.json`, so edit that file instead.',
        '',
    ]
    OUTPUT.write_bytes('\n'.join(lines).encode('utf-8'))
    print(f'Created {OUTPUT} ({len(games)} games)')

if __name__ == '__main__':
    main()
