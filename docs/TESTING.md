# Testing

The add-on was tested on real **Bedrock Dedicated Server 1.26.71** processes with simulated players. The tests run inside a copy of the shipped pack, on the same stable API versions. Only the simulated players themselves come from a separate test pack.

`tests/run_all.sh` runs everything (it needs the server in `/opt/gd/bds`, or `BDS_HOME`). `tests/check_refs.py` checks that every animation, particle, sound, icon and model that is referred to exists.

## Results of the final build
The last full run covered this exact build: **105 of 105 suites passed (1,453 checks)**, plus the two-part server restart test (8 checks). Earlier runs found real bugs, which were fixed before this one.

| Checklist item | How it was tested | Result |
|---|---|---|
| Packs load | Server log is read for errors at every start | No content errors |
| New player | Join, opening offer, first items | Pass |
| Abilities | All 96, in both evolutions, cast at real enemies; damage measured | Pass |
| Wrath, leap, meteor landing, divine speed, dive | Performed by a simulated player on a server; heights, speeds and damage measured | Pass |
| Scarred ground and light | Heal by themselves, after walking away, and after a server restart; chests untouched | Pass |
| Being worshipped | Crowds, believers and milestones, pilgrims (blessed, ignored, abandoned), every prayer, the welcome home, the hymn | Pass |
| Transformation | In the story, and with four players at once | Pass |
| Cinematics | All 33 scenes, plus each boss's introduction and ending: played to the end, then skipped halfway; camera, movement, jump and sneak checked afterwards | Pass |
| Bosses | Every move of every phase of all 11; then a full win with rewards and return | Pass |
| Story | Chapters 1 to 10 played by a bot through the real altars, menus and fights, and all three endings | Pass |
| Gods | All 16, every conversation option | Pass |
| Side quests | All 17 completed. The five timed ones (*The Weight of Water, The Slow Errand, High and Slow, The Kind Night, Listen*) were waited out in real time | Pass |
| Authority trials | Second trial with evolution, and third trial with the divine weapon, played for one Authority (Nature); the others share the same code | Pass |
| Realm | All 9 buildings at all 3 levels, costs, followers (including getting a lost one back), income, promotions, marching, a siege, forging, falling off. Paths and doorways were checked at level 1 | Pass |
| Menus | Every button pressed at ranks 1, 4, 8 and 10; text checked for errors | Pass |
| Death, leaving, reload | Dying in a boss fight, leaving during a cinematic, a damaged save, a full server restart | Pass |
| Multiplayer | Two players: shared boss, separate saves, realm visits, player damage off by default | Pass |
| World generation | All 8 structures located in a new world and compared with the ground around them | Pass |
| Speed | Four transformed players casting ultimates at the final boss | 20 ticks per second |

## What was not tested
Please read this part. No Minecraft **client** was available, so nobody has yet looked at this in the game itself.

* **How it looks and feels on a phone.** Models, animations and structures were previewed in a separate renderer, not in Minecraft. Frame rate on a phone was not measured, and the new effects are heavier than the old ones; Settings → Effects has two lighter levels.
* **Sound.** Levels were measured. Nobody has listened to the mix, including the new crowd voices.
* **Difficulty.** The bots are strong, and some are protected so that a test can finish. They show that everything can be completed, not that it is well balanced for a person.
* **Your own save after a restart.** Simulated players get a new identity each time, so the test carried the saved data over by hand. The world data and the loading of a save were tested; an ordinary player signing in again was not.
* **Touch input.** Simulated players can use items, attack and touch blocks, but do not send Jump or Sneak button presses. Dodging was tested through a fallback; double-jump flight, sneak-and-jump leaping and talking to gods, followers and pilgrims were tested by calling the same code directly, not by touch. Blocking and countering by hand were not tested.
* **Counting errands** (plant six saplings, set ten lights and so on) were advanced by the event they listen for, not by placing each block by hand.
* **Realms and consoles**, and more than four players.
* **The Marketplace validator** (`mct validate addon`) reports folder and naming conventions for Marketplace publishing. They do not affect importing the add-on yourself.

If something looks wrong, a screenshot and the text of the content log (Settings → Creator → Content Log) are enough to find it.
