# ENDLESS FRONT — Integrated Factory & Defense Systems

## Product direction
A top-down 2.5D factory-defense strategy game. Factory construction is the core preparation loop; pollution and time create escalating pressure. This is an original implementation inspired by genre conventions, not a port of Factorio source code or assets.

## Non-negotiable gameplay rules
- No enemy raids before pollution reaches the configured threshold.
- The world is continuous-looking industrial terrain. The internal placement grid is hidden except while a build tool is active.
- Every production stage uses physical inputs, machine buffers, transport and outputs. No global-inventory shortcuts for machines that are meant to be supplied by logistics.
- Power consumers stop when their network has insufficient power.
- Fluids occupy pipes/tanks and flow only through connected networks; blocked outputs stop upstream production.
- Ammunition is delivered to each weapon locally. A weapon without its own ammunition buffer cannot fire.
- Building, rotation, preview, placement validation, demolition and refunds are accessible from the construction UI, not keyboard-only.
- The player must have a safe opening window to establish the first production lines before the first raid.

## Full system catalogue

### 1. Resource extraction
- Iron, copper, coal, saltpeter, sulfur, crude oil and water deposits.
- Mining drills with per-resource extraction rates, finite deposit reserves and output buffers.
- Oil wells and water pumps as fluid producers.
- Future expansion: stone, uranium, rare metals and deep-oil fields.

### 2. Item logistics
- Basic and fast conveyor belts with four directions and visible moving items.
- Underground belts with paired entrances/exits and range limits.
- Splitters with balanced distribution, priority side and item filters.
- Inserters: basic, long-handed, fast, filter and stack variants.
- Chests: wooden/basic, steel/high-capacity, provider/requester and buffer roles.
- Machine input/output slots and explicit item buffers.
- Belt congestion, back-pressure, throughput and bottleneck diagnostics.

### 3. Fluids
- Pipe segments, underground pipes, pumps, storage tanks and machine fluid ports.
- Connected fluid networks with finite capacity, flow rate and pressure/throughput limits.
- Oil refining produces heavy fuel, diesel, gasoline and petroleum gas together.
- Chemical chains: water + saltpeter -> nitric acid; nitric acid + charcoal + sulfur -> propellant.
- Full output buffers or blocked pipes stop the relevant recipe instead of deleting products.

### 4. Power
- Burner generators and boilers using coal/charcoal/fuel.
- Steam engines/turbines, power poles and connected electrical networks.
- Solar panels and accumulators for later research tiers.
- Every powered machine has demand and operating state; brownouts throttle or stop production.
- Power poles have coverage and wire connection limits.

### 5. Manufacturing
- Furnaces/smelters, chemical plants, refineries, assemblers, ammo factories, research labs, repair stations and vehicle factories.
- Recipe definitions declare machine class, input items/fluids, output items/fluids, cycle time, power demand and pollution.
- Machine states: idle, working, input-starved, output-blocked, no-power, damaged.
- Production speed, productivity and efficiency are explicit properties.

### 6. Research and progression
- Science packs/data are physically produced and delivered to labs.
- Research has prerequisites, costs, durations and unlocks.
- Technology tiers unlock logistics, power, fluids, weapons, vehicles and advanced automation.
- Research does not grant free ammunition or equipment; unlocked items still require production.

### 7. Defense and warfare
- Walls, gates, repair turrets, basic gun turrets, heavy machine guns, cannon turrets, artillery/mortars, flamethrowers, rockets and anti-air.
- Each weapon has a defined range, target preference, fire rate, damage profile and local ammo/fuel buffer.
- Ammo types include basic rounds, heavy rounds, cannon rounds, mortar shells, rockets and anti-air missiles.
- Logistics must physically supply ammo and fuel to the weapon.
- Enemy raids attack pollution sources, exposed logistics, power and high-value production buildings.
- Enemy classes include infantry, armored units, fast raiders, artillery, air units and specialist saboteurs, introduced by progression.

### 8. Pollution and adaptive enemy AI
- Buildings emit pollution only while operating; pollution spreads and decays spatially.
- Raids are dormant below the threshold.
- Higher pollution and elapsed time increase raid size, armor, composition and attack sophistication.
- Enemies choose strategic targets, exploit weak routes, avoid concentrated defenses when possible and attack logistics/power infrastructure.
- Destroying or disabling polluting production reduces future pressure.

### 9. Player interface and quality of life
- Categorized construction palette with search/filter and unlock states.
- Placement ghosts, rotation controls, placement validity and cost preview.
- Contextual grid only while building; no permanent checkerboard overlay.
- Building inspection panel showing recipe, input/output buffers, power, pollution, health and current state.
- Logistics overlays for item routes, fluid networks, power coverage, pollution and enemy threat.
- Copy/paste settings, blueprints, deconstruction planner and repair commands as later UI features.
- Save/load, pause, speed controls and clear tutorial/onboarding.

## Implementation order (integrated releases)
1. Normalize data model: recipes, machine ports, item buffers, fluid buffers, power demand, state and pollution.
2. Complete item logistics: belt routing, splitters, underground belts, inserters, chests and machine ports.
3. Add real power networks and operating-state control.
4. Add connected fluids, pumps and tanks; migrate refinery/chemical chains.
5. Convert all production and research to machine-local inputs and outputs.
6. Add full defense supply logistics and enemy target selection against infrastructure.
7. Complete construction UI, inspection panels and overlays.
8. Balance opening grace period, resource density, production throughput, pollution and raid scaling.
9. Automated tests for transport, power, fluids, recipes, research, ammo supply, raids and save/load; package a Windows build after CI passes.

## Acceptance criteria
- A fresh game allows a player to establish a starter factory before raids begin.
- A complete ammunition chain can be built without using global inventory as a hidden input.
- A machine cannot produce without required item/fluid inputs and power.
- Blocked outputs visibly stall production and can be diagnosed.
- A turret cannot fire without local ammunition.
- A disconnected electrical network cannot power machines.
- Fluid networks respect connectivity and finite storage.
- Building placement and rotation are previewed and available from the panel.
- CI tests pass before a new Windows executable is delivered.
