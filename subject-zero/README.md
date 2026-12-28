# Subject Zero

A free city adventure for **Minecraft Bedrock** 1.26.70 or newer. A scientist, betrayed and jailed for twelve years, comes back to New York for revenge.

**This is the first build: the city itself.** Midtown Manhattan from Central Park down to 14th Street, river to river, one block for every metre, built from real map data. The story, the Fusion Machine, guns, police and the black market come next.

* **Play:** open `SubjectZero_NewYork.mcworld` with Minecraft. It is a complete world with everything inside. It is made by the steps below and is too big to be kept here.
* 11,251 houses with 80,000 storeys: rooms, furniture, shops, stairs, lifts. 44 subway stations, sewers under every street, 37,000 parked cars.
* Heights above 150 m grow at half speed, because the sky of Minecraft ends at 319.

## Building it
Python with numpy, scipy, shapely, pyarrow, pillow, numba, and a C++ compiler for `city/ldbtool.cc` (it links Mojang's leveldb). The scripts keep their working files in `/opt/sz`.

`city/download.py` (map data) → `city/prep.py` → `tools/blocks.py`, `tools/beings.py` → `city/flat2d.py` → `city/gen.py prep run` → `tools/data.py` → `tools/pack.py db world zip`

`tests/run.py <part>` starts a real Bedrock server with the city and a simulated player: `tour tour2 under lift subway steps cars`.

## Thanks
Map data © OpenStreetMap contributors, available under the Open Database License (ODbL), by way of the Overture Maps Foundation. All textures, models and code were made for this project. Shop names and adverts are invented; there is no connection with any real company or authority.
