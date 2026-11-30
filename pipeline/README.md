# Double Agent data pipeline

These scripts build the answer lists and photo sheets that are baked into `index.html`.
They were written to run from `/tmp/wd` (data) and `/tmp/img` (photos); copy them there, or edit the paths.

## Answer lists (Wikidata)
Each Wikidata topic has a fetch script and a build script:

| Topic | Fetch | Build | Output |
|---|---|---|---|
| Cities | `cities*.py` | `build_cities.py` | `cities.js` (`CITY_DATA`) |
| Natural wonders | `wonders*.py`, `wonders_more.py` | `build_wonders.py` | `wonders.js` |
| Films | `films*.py` | `build_films.py` | `films.js` |
| Video games / music | `games*.py`, `music*.py` | `build_gm.py` | `games.js`, `music.js` |
| Landmarks | `landmarks.py` | `build_landmarks.py` | `landmarks.js` |
| Novels | `novels.py` | `build_novels.py` | `novels.js` |
| TV series | `tv.py` | `build_tv.py` | `tv.js` |
| Football clubs | `clubs.py` | `build_clubs.py` | `clubs.js` |

- `sq.py` (in `images/`) runs a SPARQL query with retries; `alias_for.py` fetches English alternative names.
- `emit.py` turns entities into the compact `X_DATA` format (`n` names, `o` rarity 1–5, `a` aliases, `c` ISO codes, `t` rules). Rarity is rank-based on Wikidata sitelinks: top 3% common, then 7%, 15%, 25%, rest very rare. `RENAME` gives familiar display names.
- `wire.py` injects the `.js` outputs into `index.html` and registers new topics (`TYPES`, `ORDER`, icons, emoji).

### Rules for adding a topic
1. Only use rules that Wikidata can decide for every entry. If a property (genre, date, country) is patchy, keep only entities that have it, so a missing entry reads as "not in our list" rather than a wrong miss.
2. Every theme needs an axis (`r` printed-side category, `c` the other side), a difficulty, a label and a domain (used for the hint).
3. Test with 60 days × 3 levels: no failed puzzles, sensible near misses.
4. No sites of atrocities, no photos of real people, no film posters, game covers or club crests.

## Photos
`images/bg2.py` downloads 250px thumbnails from Wikimedia Commons via `Special:FilePath?width=250` (the direct thumbnail URL is blocked for bots). `assemble2.py` builds 96px sprite sheets (`img/{topic}_{k}.webp`) and writes the `PHOTO` manifest and `img/credits.json`.
