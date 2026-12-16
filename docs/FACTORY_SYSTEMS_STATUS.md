# ENDLESS FRONT 0.6.0 — Factory Systems Status

## Integrated in the current prototype

- Machine-local solid input/output buffers and finite output capacity with back-pressure.
- Conveyor transport with four directions, placement previews and rotation.
- Splitters with alternating two-branch distribution.
- Paired underground belt entrances/exits.
- Directional, power-consuming inserters.
- Storage chests that accept and re-feed belt items.
- Coal-fired generators, power poles, connected electrical networks and demand-based fuel consumption.
- Solar panels unlocked by research.
- Groundwater deposits and water pumps.
- Pipe networks, fluid pumps and finite fluid tank storage.
- Refinery fluid outputs and a staged nitric-acid / charcoal / sulfur / gunpowder chain.
- Machine-local ammo production and local ammunition buffers on advanced turrets.
- Research lab input logistics and technology unlocks.
- Pollution threshold before raids, local pollution clouds and escalating enemy targeting.
- Construction palette, contextual placement grid, placement ghost, deconstruction and hover inspection of solid/fluid buffers and power state.

## Still planned; not represented as complete

- Steam boilers/turbines, power storage and day/night solar variation.
- Splitter filters/priorities, fast belts and more inserter variants.
- Circuit network, combinators, sensors and programmable conditions.
- Train logistics, vehicle production and logistic robots.
- Blueprints, copy/paste, deconstruction planner and robust save/load.
- Expanded enemy factions, air units, artillery and adaptive attack tactics.
- Full balancing pass and manual visual gameplay review.

## Verification

The Python validation workflow has passed the integrated systems test suite. A Windows standalone executable is built by CI; deliver it only after the current build run and artifact upload complete.
