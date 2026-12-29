# Subject Zero

A free city adventure for **Minecraft Bedrock** 1.26.70 or newer. A scientist, betrayed and jailed for twelve years, comes back to New York for revenge.

**1.0.0 is the whole game:** the city, the laboratory in the sewers, the Fusion Machine, guns, police, the black market and a story in five chapters. How to play: [docs/PLAY.md](docs/PLAY.md).

* **Play:** open `SubjectZero_NewYork.mcworld` with Minecraft. It is a complete world with everything inside. It is made by the steps below and is too big to be kept here.
* **City:** Midtown Manhattan from Central Park down to 14th Street, river to river, one block for every metre, from real map data. 11,251 houses with 80,000 storeys, 4,184 shops you can walk into, 44 subway stations, sewers under the streets, 37,000 parked cars.
* **Experiments:** 32 kinds of DNA, 1,024 mixes with two chambers, 32,768 with three. Every kind brings its own body parts and its own power.
* Heights above 150 m grow at half speed, because the sky of Minecraft ends at 319.

## Building it
Python with numpy, scipy, shapely, pyarrow, pillow, numba, and a C++ compiler for `city/ldbtool.cc` (it links Mojang's leveldb). The scripts keep their working files in `/opt/sz`.

`city/download.py` (map data) → `city/prep.py` → `tools/blocks.py`, `tools/folk_export.py`, `tools/items.py`, `tools/sounds.py`, `tools/particles.py` → `city/flat2d.py` → `city/gen.py prep run` → `tools/data.py` → `tools/pack.py db world zip`

`tests/run.py <part>` starts a real Bedrock server with the city and a simulated player: the city (`tour tour2 under lift subway steps cars shops shops2`), the game (`things capture mix mix2 police trade pages events save`) and the story (`story story2 tower film film2 film3 film4 film5 ends ends2 ends3`).

## Thanks
Map data © OpenStreetMap contributors, available under the Open Database License (ODbL), by way of the Overture Maps Foundation. All textures, models and code were made for this project. Shop names and adverts are invented; there is no connection with any real company or authority.
