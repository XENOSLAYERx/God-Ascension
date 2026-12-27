# God System: Divine Ascension

A story-driven RPG add-on for **Minecraft Bedrock** (phones, tablets, Windows, consoles). You begin as an ordinary mortal who is killed by something in an old ruin, and woken by a machine that has failed thirteen times to make a god. You are the fourteenth.

* **Play:** import `dist/GodSystem_DivineAscension.mcaddon`. See [docs/INSTALL.md](docs/INSTALL.md).
* **What is in it, and how to play:** [docs/FEATURES.md](docs/FEATURES.md)
* **What was tested, and what was not:** [docs/TESTING.md](docs/TESTING.md)

Requires Minecraft Bedrock **1.26.70 or newer**. No experimental toggles. Works with cheats and achievements settings however you like them.

## Working on it

| Folder | What it holds |
|---|---|
| `packs/BP` | Behaviour pack. All game logic is readable JavaScript in `packs/BP/scripts`, on the stable Script API (`@minecraft/server` 2.12.0, `@minecraft/server-ui` 2.4.0) |
| `packs/RP` | Resource pack: models, animations, textures, particles, sounds, fonts |
| `tools` | Python generators for models, textures, animations, particles, sounds, structures and item/entity JSON |
| `tests` | Automated suites that run on a real Bedrock Dedicated Server |
| `dist` | The importable `.mcaddon` and a zip of this source |

`python3 tools/build.py` regenerates everything and writes `dist/`. It needs Python 3 with numpy and Pillow, and ffmpeg for the sounds. Files in `packs/BP/scripts` are written by hand and are never overwritten, except `data/gen.js` and `data/content.js`.

Every model, texture, sound and structure was made for this project by those generators. Nothing was copied from other packs. The lettering uses the typeface Cinzel (SIL Open Font License, see `assets/fonts/OFL.txt`).
