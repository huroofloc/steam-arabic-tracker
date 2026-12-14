# Steam Arabic Tracker

How many games on Steam support Arabic, and is that number growing?

Steam lets you filter by language, but nobody keeps a running record for Arabic.
This repo checks the Steam store once a week and saves the numbers, so you can see
the trend over time, the share by genre, and which best sellers still skip Arabic.

**Live page:** https://huroofloc.github.io/steam-arabic-tracker/

<!-- STATS:START -->
_Last update: 2026-12-15_

| | Games | With Arabic | Share |
|---|---:|---:|---:|
| All released games | 134,381 | 6,910 | 5.1% |
| Global top sellers | 6,568 | 577 | 8.8% |
| Top 100 sellers | 100 | 26 | 26% |
| Released in the last 30 days | 5,011 | 408 | 8.1% |

**Arabic share by genre**

| Genre | Games | With Arabic | Share |
|---|---:|---:|---:|
| Sports | 6,021 | 539 | 8.9% |
| Puzzle | 26,534 | 2,373 | 8.9% |
| Racing | 5,027 | 434 | 8.6% |
| Casual | 63,570 | 4,477 | 7.0% |
| Simulation | 31,339 | 2,027 | 6.5% |
| Strategy | 30,968 | 1,616 | 5.2% |
| Indie | 78,609 | 4,031 | 5.1% |
| Action | 56,203 | 2,704 | 4.8% |
| Adventure | 52,865 | 2,412 | 4.6% |
| Horror | 16,129 | 709 | 4.4% |
| RPG | 24,597 | 775 | 3.1% |
| Visual Novel | 9,305 | 177 | 1.9% |

**Best sellers that still don't support Arabic** (top 10)

1. [Path of Exile 2](https://store.steampowered.com/app/2694490/) (#1 in global top sellers)
2. [Counter-Strike 2](https://store.steampowered.com/app/730/) (#2 in global top sellers)
3. [Dota 2](https://store.steampowered.com/app/570/) (#3 in global top sellers)
4. [ROB RUN](https://store.steampowered.com/app/4262460/) (#4 in global top sellers)
5. [Drunken Goddess Reflux](https://store.steampowered.com/app/4150720/) (#5 in global top sellers)
6. [Warframe](https://store.steampowered.com/app/230410/) (#7 in global top sellers)
7. [AION 2](https://store.steampowered.com/app/3393110/) (#9 in global top sellers)
8. [Dirt Town](https://store.steampowered.com/app/5275590/) (#11 in global top sellers)
9. [Warhammer 40,000: Dawn of War IV](https://store.steampowered.com/app/2272360/) (#12 in global top sellers)
10. [Dead by Daylight](https://store.steampowered.com/app/381210/) (#13 in global top sellers)
<!-- STATS:END -->

## What's in here

| File | What it is |
|---|---|
| `data/history.csv` | One row per weekly check: totals, top sellers, last 30 days |
| `data/arabic_games.csv` | Every released game that lists Arabic, with release date and the date we first saw it |
| `data/latest.json` | Latest numbers, genre table, new Arabic games since the last check, best sellers without Arabic |
| `tracker.py` | The script. Python 3, no dependencies |

## How it counts

- Source: the public Steam store search, games only (no DLC, soundtracks or software), US store.
- "Supports Arabic" means the game lists Arabic in its supported languages on Steam:
  interface, subtitles or audio. Steam's search doesn't split those apart.
- "Released games" are games with a release date on the store (upcoming games are left out).
- "Global top sellers" is Steam's own top sellers list at the time of the check.
- Numbers come from what developers declare on their store page. A game can list Arabic
  and still have broken text, and a few games support Arabic without listing it.

## Run it yourself

```
python tracker.py
```

It takes about 15 to 20 minutes because it waits between requests to stay polite with Steam.
A GitHub Action runs it every Monday and commits the new data.

## Use the data

The data is free to use under CC BY 4.0. Please link back to this repo.
The code is under the Apache 2.0 license.

---

Made by [Huroof](https://huroofloc.com), an Arabic localization team for games and apps.
If your game is on the list and you're thinking about Arabic, we're happy to help.
