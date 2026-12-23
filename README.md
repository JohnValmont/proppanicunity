# Prop Panic live content

Whatever is merged into `main` here reaches players the next time they open the game or return to its lobby. No new APK or AAB is needed.
A change takes about five minutes to show up, because GitHub keeps copies for that long.

## What you can change

| What | Where |
|---|---|
| Prices, rewards, double-coin events, jobs, round length, damage, throw speed | `game.json` |
| Names, descriptions, any fixed text on screen (`"words": {"FIGHT": "BRAWL"}`) | `game.json` |
| The **What's New** screen (`whatsNew`) | `game.json` |
| Put a "coming soon" fighter on sale: change its price from `-1` | `game.json` |
| Replace a sound: a file with the same name, such as `star.ogg` | `sounds/` |
| Replace the song: one file called `music.ogg`; it loops from start to end | `sounds/` |
| New or replaced hats and fighters (`.toy`, made with `Art/build.py` in the game project), plus a line in `game.json` | `models/Props/`, `models/Toys/` |
| Floor picture (`floor.png`), icons (`icons/star.png`) | `pictures/` |

Sounds must be `.ogg`: `ffmpeg -i song.mp3 -map 0:a -c:a libvorbis -q:a 6 sounds/music.ogg`

## Telling players: What's New

Put a new entry **at the top** of `whatsNew` in `game.json`, with an `id` you haven't used before. It opens by itself once for every player and stays readable from the lobby.

```json
{ "id": "3.0.1", "title": "Double coin weekend", "date": "2 Jan 2027", "lines": ["Every fight pays double until Sunday", "Raiko is in the shop"] }
```

Up to 6 lines, 110 letters each. Without a new entry an update arrives silently.

## What still needs a new AAB

New buttons, screens, modes and controls, bug fixes in code, the app icon, and anything to do with payments or permissions. Google Play does not let apps download new code.

## How to update

1. Change files on a branch and open a pull request. The check tells you if something is wrong.
2. Merge it. `manifest.json` is written for you; don't edit it.
3. To undo an update, press **Revert** on the pull request and merge that.

Never remove or reorder fighters, hats, paints or moves; add new ones at the end.
The game can only read this repo while it is public. Don't put passwords, keys or unreleased secrets here.
