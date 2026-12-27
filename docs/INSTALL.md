# Installing

## Phone, tablet or Windows
1. Copy `GodSystem_DivineAscension.mcaddon` to the device and open it. Minecraft starts and imports two packs.
   *Android:* if it opens in another app, long-press the file, choose **Open with**, then **Minecraft**. *iPhone/iPad:* tap it in Files, then **Share**, then **Minecraft**.
2. Create a world (a new one is best). Under **Behaviour Packs**, activate **God System: Divine Ascension**. The resource pack comes along by itself; if it does not, activate it under **Resource Packs**.
3. No experiments are needed. Survival and Easy or Normal difficulty are recommended.
4. Enter the world. The opening offers to play after a few seconds.

Updating: remove the old version in **Settings → Storage**, import the new one, and activate it again in the world. Progress lives in the world, not in the pack. The chat then shows the version twice, for scripts and for pictures. Both must be the same: an old world can hold on to an old resource pack; remove it from the world and add the new one.

## Realms and dedicated servers
Realms: activate the packs on the world, then upload it. Dedicated server: unzip the `.mcaddon`, put `GodSystem_BP` in `behavior_packs` and `GodSystem_RP` in `resource_packs`, and list both in the world's `world_behavior_packs.json` and `world_resource_packs.json`. Set `texturepack-required=true`.

## Controls (touch)
| You do | It does |
|---|---|
| Tap **Use** with the *Divine System* item | Opens the menu |
| **Sneak + Use** with the *Divine System* item | Transform, or return to normal |
| **Use** with the *Divine Focus* | Casts the selected ability |
| **Sneak + Use** with the *Divine Focus* | Next ability |
| Attack with the *Divine Focus* | Four-hit combo; **Sneak + attack** is a heavy blow |
| Tap **Sneak** twice | Dodge; nothing can hurt you during it |
| Hold **Sneak** (or leave it on) | Block. Raise it just before a blow lands to counter |
| **Jump, then Jump** in the air (rank *God* and later) | Fly; Sneak to descend |
| **Sneak + Jump** (rank *Demigod* and later) | Leap over houses |
| Fall from high up | Meteor landing |
| Keep sprinting | Divine speed |
| In flight: **Sneak** while looking down | Dive |
| Pilgrims kneeling around you: cast, sneak, or tap one | Bless them |
| **Use** with the *War Horn* | Orders for your army, or call a god |
| **Sneak + Use** with the *War Horn* | Your army charges at what you look at |
| Hit a kneeling boss | Finishing move |
| *Sigil* items | Each casts one ability, for one-tap casting from the hotbar |
| In a cinematic: **Jump** / **Sneak twice** | Faster / skip |

## If something looks wrong
* `/gs:fix` puts camera, controls, items and form back in order. `/gs:skip` ends a cinematic. `/gs:menu` opens the System. They work without cheats.
* Characters or objects are missing: `/gs:look` shows the version and puts one model of each kind in front of you for 15 seconds. Those you cannot see are the ones your device does not draw.
* Text shows codes such as `gs_d05_`, or none at all: `/gs:text` switches between painted and plain text. It is also under Settings. Another pack that changes the HUD can cause this.
* Everything is purple and black, or enemies are invisible: the resource pack is not active.
* The phone is slow: **Divine System → Settings → Effects: Light** (or Minimal). It also helps to turn off camera shake, damage numbers, or set cinematics to Short.

## For creators and reviewers
With cheats on, jump anywhere with `/scriptevent gs:dev <what> <value>`:

`rank 7` · `level 40` · `authority void` · `evolve 1` · `chapter 5` · `essence 500` · `points 20` · `followers 5` · `items` · `believers 50` · `pilgrims 7` · `prayer rain` · `praise ult` · `wrath` · `boss vaelkor` · `scene rank_10` · `reset`

Use `scene x` or `boss x` to list every name. `reset` erases your progress.
