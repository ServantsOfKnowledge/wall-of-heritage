# Wall of Heritage

[![Wall of Heritage: a world map of the heritage sites in the guide](assets/og.png)](https://servantsofknowledge.github.io/wall-of-heritage/)

**The world's monuments and heritage sites on one map and one wall: every UNESCO World Heritage site, every monument protected by the Archaeological Survey of India, and the festivals, solstices and free days when they come alive.**

It is a sister of **[Wall of Archives](https://servantsofknowledge.github.io/wall-of-archives/)**, **[Wall of Galleries](https://servantsofknowledge.github.io/wall-of-galleries/)**, **[Wall of Museums](https://servantsofknowledge.github.io/wall-of-museums/)** and **[Wall of Libraries](https://servantsofknowledge.github.io/wall-of-libraries/)**, and is built the same way: one static site, no account, no ads, works offline after the first visit.

## What you can do with it

| You want to… | Where to go |
|---|---|
| See every UNESCO and ASI site on a world map, zoom into a state or city | **Map** |
| Browse hand-picked places by region, as a wall of boxes | **Wall** |
| Filter by list (UNESCO World Heritage, ASI protected) or kind: temples, forts, ruins, caves, tombs, towns, stepwells, nature | The chips under the tabs |
| Find what's on this month and next: dance festivals at temples, solstice sunrises, heritage days | **Events** |
| Open a place: what it is, one treasure to look for, how to visit | Tap a box or a dot |
| Get a surprise, stamp a heritage passport, find monuments near you | **Surprise me**, **Passport**, **Map → Heritage near me** |

Links are shareable: `#map`, `#events`, and `#a-hampi` opens one place.

## Two layers

- **The world map** (`data/world-heritage.json`, built by `tools/world_heritage.py`): every Wikidata item with a World Heritage Site ID (P757) or the World Heritage designation (P1435 = Q9259), and every item with an ASI monument ID (P1371), that has coordinates. The `list` column says which list each is on.
- **The wall** (`data/heritage.json`, built by `tools/heritage.py`): a hand-picked list of 112 places in 42 countries, a third of them in India.

All the data work runs in GitHub Actions, not by hand: `world-heritage.yml` (weekly, and on any push to the tools) rebuilds the wall, fetches the world layer, adds states, cities and Commons photos; `photo-copies.yml` keeps local copies of the wall's photos; `news.yml` gathers heritage news daily.

## Run it

Any static server: `python3 -m http.server` in this folder, then open http://localhost:8000. To publish, turn on GitHub Pages from the root of the main branch.

## Add a place or an event

Add a row to `A` (and its id to `UNESCO` or `ASI`) in `tools/heritage.py` and push: the Action rebuilds `data/heritage.json`. Places added on Wikidata reach the map at the next weekly refresh.

## Licence

Code: MIT. Data: see [LICENSE-DATA.md](LICENSE-DATA.md).
