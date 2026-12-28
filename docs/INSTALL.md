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

## The Test Kit: try and spawn everything
**How to get it:** type `/gs:test`, or take the *Test Kit* from the Creative inventory, or open **Divine System → Settings → Test Kit**. It works for operators, the owner of the world, and anyone in Creative mode.

**Use** opens it. **Sneak + Use** does the last thing again, or stops what is running. It also works in the middle of a fight, a dungeon or another world.

| Page | What it does |
|---|---|
| Me | Unlock everything at once, or set rank, level, points, Essence, followers and gods one by one. *Give me back my progress* undoes it all |
| Items | Every item in the add-on, by drawer; whole armour sets; all twelve soul enchantments; the next shape of a weapon |
| Spawn | Every mob (1, 3 or 10, and standing still if you like), every divine beast at any age, a titan, the challengers, the gods, all villagers and followers |
| Boss fights | Every boss and challenger, also as an *easy fight*. During a fight: next part, to its knees, win now, leave |
| Powers | All 96 abilities, all transformations and evolutions, training targets, Wrath and Overdrive |
| Places | Dungeons (whole, or one kind of room, with curses), the four worlds (light every lamp, go to an island, fight the master), your realm with every building, and all 90 buildings and both villages placed in front of you |
| Cutscenes | Each one, or a whole group in a row |
| Events and praise | Falling star, gods fighting, siege, travellers, titan, pilgrims, prayers, cheering |
| Story | Jump to any step of any chapter, or finish the current step |
| Models and animations | Shows every model with its name, a few at a time, and every move. **If one is invisible on your device, its name tells us which** |
| Effects and sounds | All effects by Authority, all music and sounds |
| Switches | Nothing can hurt me, endless energy, no waiting, one blow is enough, time and weather |
| Check everything | Tries every creature, model, item, building, power, treasure and cutscene in half a minute and lists what is missing |
| Stop and clean up | Sends away what you spawned, takes back buildings, ends fights and brings you home |

**Your own progress is safe:** before the kit changes anything about your character it puts the real one away. *Me → Give me back my progress* returns it, even days later. Two things stay: items you were given, and what was built in your realm. A village cannot be taken back; the last six other buildings can. Use a separate world if you want to be sure that nothing is left over.

## For creators and reviewers
With cheats on, you can also jump anywhere with `/scriptevent gs:dev <what> <value>`:

`rank 7` · `level 40` · `authority void` · `evolve 1` · `chapter 5` · `essence 500` · `points 20` · `followers 5` · `items` · `believers 50` · `pilgrims 7` · `prayer rain` · `praise ult` · `wrath` · `boss vaelkor` · `scene rank_10` · `reset`

Use `scene x` or `boss x` to list every name. `reset` erases your progress.
