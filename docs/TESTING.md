# Testing

The add-on was tested on real **Bedrock Dedicated Server 1.26.71** processes with simulated players. The tests run inside a copy of the shipped pack, on the same stable API versions. Only the simulated players themselves come from a separate test pack.

`tests/run_all.sh` runs everything (it needs the server in `/opt/gd/bds`, or `BDS_HOME`). `tests/check_client.py` compares every file only a device reads with Mojang's own. `tests/check_refs.py` checks that every animation, particle, sound, icon and model that is referred to exists.

## Results of the final build
Version 3.1.0: **230 suites run (5,081 checks), including two tests across a real server restart.** 45 of them tap through the new Test Kit: every page, every boss from start to end, all 96 abilities, all four worlds, every cutscene it offers, and giving back the real progress. Three suites reported a problem:

* The Burning Forge: a player who was falling off the island when the boss died kept falling during the finishing cutscene, too far away for a device to draw it. Players are now put back on the arena first.
* Four rows in the Test Kit's menus were longer than their place on a phone. They were shortened.
* One old boss test could not print its own message. The test was corrected; the boss was fine.

Those three, four more boss fights, the other three worlds and three other suites that use the changed code were run again and passed. The rest of the full run was not repeated after these fixes. Apart from the error that a test causes on purpose, the log only holds warnings from a menu test that asked for every weapon in the same moment it travelled to another world.

The rule for who may use the kit was checked with stand-ins, because players in these tests are always operators.

**Two suites were not run on this version:** `story 10-10:0` and `story 10.2-10:1`, which play the last chapter to its end with a bot for two of the three endings. The third ending (`story 10.2-10:2`) and the cinematics of all three endings were run and passed. In an earlier version `story 10.2-10:1` had failed because an effect in the cinematic for the last rank was 205 blocks away. That is now explained: it is debris from an impact, left for a moment in the place the camera has already gone from, so nobody can see it. The test now measures the distance to the camera too, and reports such leftovers separately.

**What a server cannot test.** Versions 2.0.0 and 2.1.0 passed on servers, and on a real phone every god, mob and object was invisible. A server never reads the files that tell a device how to draw. One drawing rule had a formula where the game's own files only ever have `true`, and all rules shared that file; items in the hand, which use the game's own rule, were visible. Gods, mobs and worn regalia now use the game's own rule as well, and each remaining rule has its own file. `tests/check_client.py` compares all such files with Mojang's own, field by field. Pictures in messages and menus were pink wherever their name was put together in more than one step; `tests/check_refs.py` now rejects that. **None of this has been confirmed on a device yet.** `/gs:look` shows the running version and one model of each kind.

| Checklist item | How it was tested | Result |
|---|---|---|
| Test Kit | Every page opened and tapped by a simulated player; everything it spawns, starts and gives is checked afterwards, and so is what is left after cleaning up | Pass |
| Packs load | Server log is read for errors at every start | No content errors |
| New player | Join, opening offer, first items | Pass |
| Abilities | All 96, in both evolutions, cast at real enemies; damage measured | Pass |
| Wrath, leap, meteor landing, divine speed, dive | Performed by a simulated player on a server; heights, speeds and damage measured | Pass |
| Scarred ground and light | Heal by themselves, after walking away, and after a server restart; chests untouched | Pass |
| Being worshipped | Crowds, believers and milestones, pilgrims (blessed, ignored, abandoned), every prayer, the welcome home, the hymn | Pass |
| Transformation | In the story, and with four players at once | Pass |
| Cinematics | All 36 scenes, including each boss's introduction and ending: played to the end, then skipped halfway; camera, movement, jump and sneak checked afterwards | Pass |
| Transformations and finishing moves | All 11 bosses transform and break their arena, kneel, and are finished by a player; all 16 finishing-move cameras played | Pass |
| Allied gods | All 16 called into a fight; refusals and waiting times | Pass |
| Army and War Horn | Orders, charge, arenas, wounded soldiers, going home | Pass |
| World events | Falling star, sky duel (helping and cheering), raid won and raid abandoned, travellers, and the timing of events | Pass |
| Bosses | Every move of every phase of all 11; then a full win with rewards and return | Pass |
| Story | Chapters 1 to 10 played by a bot through the real altars, menus and fights, and one of the three endings | See the note above |
| Gods | All 16, every conversation option | Pass |
| Side quests | All 17 completed. The five timed ones (*The Weight of Water, The Slow Errand, High and Slow, The Kind Night, Listen*) were waited out in real time | Pass |
| Authority trials | Second trial with evolution, and third trial with the divine weapon, played for one Authority (Nature); the others share the same code | Pass |
| Realm | All 9 buildings at all 3 levels, costs, followers (including getting a lost one back), income, promotions, marching, a siege, forging, falling off. Paths and doorways were checked at level 1 | Pass |
| Menus | Every button pressed at ranks 1, 4, 8 and 10; text checked for errors | Pass |
| Death, leaving, reload | Dying in a boss fight, leaving during a cinematic, a damaged save, a full server restart | Pass |
| Cinematic staging | The player's body follows the camera into the sky and comes back to the same spot; every character and object stays close enough to be drawn (the game draws nothing beyond 70 blocks) | Pass |
| Painted text | Every speaker, title and icon the scripts can name has its picture; layout rules evaluated for every kind of message | Pass (outside the game) |
| Villages | Generated in a new world, lit, no joints left over; people by day and night, shops, renown, all nine kinds of work on the board | Pass |
| Challengers | All twelve met, fought and beaten; losing, refusing, laughing, and one who joins after three wins | Pass |
| Dungeons | Three full descents with their rulers; every kind of room alone; losing all lives; leaving | Pass. In the full descents some rooms were solved by the test directly |
| The four worlds | Entering, every bridge measured for holes, every island woken, all four owners beaten, falling, dying, going home | Pass |
| Divine beasts | All three: hatching, growing, following, riding, flying, fighting from the saddle, falling and coming back | Pass |
| World titans | The whole fight; the titan getting up again; the walk past; the horn; 100+ filled chests under a kneeling titan (all intact, nothing doubled); the server stopped in the middle of it | Pass |
| Weapons, suits, Soul Altar | Every gift and skill, every suit, binding and waking | Pass |
| Multiplayer | Two players: a dungeon, one of the four worlds and a titan fight together; shared boss, separate saves, realm visits, player damage off by default | Pass |
| World generation | All 8 structures located in a new world and compared with the ground around them | Pass |
| Speed | Four transformed players casting ultimates at the final boss | 20 ticks per second |

## What was not tested
Please read this part. No Minecraft **client** was available here. One screenshot from a real iPhone (version 2.0.0) showed problems that no server test could see: gods too far away to be drawn, a plain sky, and text that looked poor. Later versions fixed those, and version 2.1.2 has been played on a phone. A screenshot of version 2.2.0 or earlier showed enchanted swords losing their blade: the material the game uses for enchanted items drops half-transparent pixels, and glowing pixels are stored that way. Version 2.2.1 gives enchanted weapons a solid copy of their texture; `tests/check_refs.py` now checks for it. That fix, and everything new in version 2.2.0 (the reworked cinematics, transformations, finishing moves, allied gods, the army and world events) has so far been seen only in a separate preview program, not in the game.

* **The painted text and menus.** Dialogue boxes, titles, notices, bars and menus are drawn by the resource pack's `ui/hud_screen.json` and `ui/server_form.json`. They use only documented features, were compared with Mojang's own files for 1.26.70, and were drawn by a small stand-in program that follows their rules, with the real text of the real menus. They have not been run in Minecraft. If you see codes such as `gs_d05_` or no text at all, use `/gs:text` to switch to plain text.

* **Everything new in version 3** (villages, challengers, dungeons, worlds, beasts, titans, weapon skills, the Soul Altar) has only been run on servers. Nobody has seen it on a screen yet. The parts most worth a look: climbing a titan, flying a beast with touch controls, and the frame rate in a village.
* **How it looks and feels on a phone.** Models, animations and structures were previewed in a separate renderer, not in Minecraft. Frame rate on a phone was not measured, and the new effects are heavier than the old ones; Settings → Effects has two lighter levels.
* **Sound.** Levels were measured. Nobody has listened to the mix, including the new crowd voices.
* **Difficulty.** The bots are strong, and some are protected so that a test can finish. They show that everything can be completed, not that it is well balanced for a person.
* **Your own save after a restart.** Simulated players get a new identity each time, so the test carried the saved data over by hand. The world data and the loading of a save were tested; an ordinary player signing in again was not.
* **Touch input.** Simulated players can use items, attack and touch blocks, but do not send Jump or Sneak button presses. Dodging was tested through a fallback; double-jump flight, sneak-and-jump leaping and talking to gods, followers and pilgrims were tested by calling the same code directly, not by touch. Blocking and countering by hand were not tested.
* **Counting errands** (plant six saplings, set ten lights and so on) were advanced by the event they listen for, not by placing each block by hand.
* **Realms and consoles**, and more than four players.
* **The Marketplace validator** (`mct validate addon`) reports folder and naming conventions for Marketplace publishing. They do not affect importing the add-on yourself.

If something looks wrong, a screenshot and the text of the content log (Settings → Creator → Content Log) are enough to find it.
