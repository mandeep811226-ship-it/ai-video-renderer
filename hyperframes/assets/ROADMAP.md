

## MOTION asset library — categorized delivery plan (2026-12-28)

The asset library is a reusable, local-first SVG collection for HyperFrames scenes. Each asset must have catalog metadata, documented actions, a stable anchor/pivot, source and licence provenance, and `approved: false` until visual review. Production scenes may use only approved assets. Preview scenes may exercise unapproved assets. Missing names or unsupported actions must fail loudly; no generic substitute is permitted.

### Batch 1 — Core story primitives (implemented; visual correction in progress)
- People: man, woman (idle and walk)
- Animals: bird (fly)
- Nature: tree (sway), sun (glow)
- Weather: cloud (drift)
- Buildings: house (static)
- UI: arrow (draw), label (appear)

### Batch 2 — People and everyday roles
- People: child, teenager, older adult, teacher, student, doctor, nurse, farmer, worker, engineer, scientist, driver, police officer, firefighter, shopkeeper, presenter, family group
- Actions: idle, walk, run, point, wave, sit, stand, carry, read, write, talk, work
- Variants: front/side/three-quarter only where needed; inclusive body silhouettes and clothing without caricature.

### Batch 3 — Landscapes, terrain and natural environments
- Terrain: mountain, hill, valley, cliff, cave, island, riverbank, lake, waterfall, ocean, beach, desert, snowfield
- Vegetation: grass patch, bush, flower, crop row, pine tree, palm tree, deciduous tree, cactus
- Environment layers: foreground/midground/background terrain, rocks, soil cross-section, sky gradient and horizon
- Actions: water flow, leaf flutter, plant grow, terrain reveal, parallax-ready static layers.

### Batch 4 — Buildings, rooms and civic places
- Homes: hut, apartment block, house variants, school, classroom, hospital, clinic
- Civic/commercial: office, factory, shop, market, bank, station, airport, bridge, road, temple/gurdwara/church/mosque as neutral architectural structures
- Interiors: room, desk, chair, table, bed, shelf, window, door, stairs, whiteboard
- Actions: door open, lights on/off, construction reveal, smoke/steam only when scene-appropriate.

### Batch 5 — Transport and machines
- Road: bicycle, motorcycle, car, bus, truck, tractor, ambulance, fire engine
- Rail/air/water: train, metro, airplane, helicopter, boat, ship
- Mechanisms: wheel, gear, axle, lever, pulley, crankshaft, piston, valve, belt, motor, battery, generator
- Actions: wheel rotate, piston reciprocate, gear rotate, vehicle travel, propeller spin; mechanical relationships must be geometrically coherent.

### Batch 6 — Science, education and lab equipment
- Lab: beaker, test tube, flask, dropper, microscope, telescope, thermometer, balance, magnet, battery, bulb, switch, wire
- Biology: cell, nucleus, mitochondrion, chloroplast, leaf cross-section, flower anatomy, human heart, lungs, brain, skeleton, digestive tract
- Physics/chemistry: atom, molecule, circuit, wave, ray, force vectors, reaction vessel, periodic-table tile
- Maths: axes, graph, geometric solids, compass, ruler, protractor, fraction tiles, number line
- Actions: pour, bubble, glow, rotate, connect, pulse, grow, reveal.

### Batch 7 — Daily objects, tools and materials
- Furniture and household: lamp, fan, clock, phone, laptop, book, cup, bottle, plate, cooking pot, refrigerator, washing machine
- Tools: hammer, screwdriver, wrench, saw, spanner, shovel, plough, scissors, paintbrush
- Materials: wood, metal, glass, plastic, fabric, paper, soil, stone, water, oil
- Actions: open/close, switch, rotate, cut, pour, assemble, disassemble.

### Batch 8 — Food, agriculture and commerce
- Food: grain, wheat, rice, bread, fruit set, vegetable set, milk, egg, water glass, meal plate
- Agriculture: seed, sprout, crop, irrigation channel, field, silo, livestock, dairy tools
- Commerce: coin, banknote, wallet, cash register, shopping basket, parcel, delivery box, storefront sign
- Actions: plant, grow, harvest, weigh, exchange, pack, deliver.

### Batch 9 — Animals and ecosystems
- Domestic: dog, cat, cow, buffalo, goat, sheep, horse, hen, duck, fish
- Wild: elephant, tiger, lion, deer, monkey, bear, snake, frog, turtle
- Birds/insects: pigeon, crow, sparrow, eagle, butterfly, bee, ant, mosquito
- Ecosystem: nest, hive, web, burrow, pond life, food-chain arrows
- Actions: walk, run, fly, swim, flap, hop, graze; gait and wing pivots require frame-by-frame review.

### Batch 10 — Weather, space and earth systems
- Weather: rain cloud, storm cloud, lightning, raindrop, snowflake, wind, rainbow, fog
- Space: moon, stars, planets, earth, satellite, rocket, orbit path, constellation
- Earth systems: volcano, tectonic plates, water cycle set, atmosphere layers, sun-earth-moon system
- Actions: orbit, rotate, rain, drift, erupt, flow, illuminate.

### Batch 11 — UI, diagrams and data storytelling
- UI: speech bubble, thought bubble, card, badge, pointer, cursor, button, panel, timeline, progress marker
- Diagram: bracket, connector, dashed path, callout, numbered marker, legend, divider, comparison frame
- Data: bar chart, line chart, pie chart, table, axis, grid, trend arrow
- Actions: draw, appear, highlight, count-up, trace, reveal.

### Batch 12 — Advanced cinematic and specialist sets
- Scene kits: city street, village, classroom, hospital ward, farm, forest, mountain trail, factory floor, laboratory, road junction
- Effects: dust, steam, smoke, sparks, glow, shadow, light beam, reflection, water ripple, debris
- Characters/props: crowd silhouettes, audience, team group, stage, podium, camera, microphone
- Specialist topic packs added only against real use cases and with provenance review.

### Delivery gates for every batch
1. Add SVGs under `hyperframes/assets/<category>/<name>.svg`; no remote runtime asset URLs.
2. Add catalog entries with name, category, tags, actions, size, anchor, source, licence and `approved: false`.
3. Separate articulated parts and define real pivots; character limbs must have shoulder, elbow, hip, knee and foot control points where the action needs them.
4. Use one consistent palette, outline width and visual language within the core library; specialist packs may extend only through a documented design-system decision.
5. Add a preview page showing every new asset and each supported action; add deterministic test scenes for interactions.
6. Render contact sheets at 0.5-second intervals; check clipping, overlap, joint integrity, foot/ground contact, semantic recognisability and seeking determinism.
7. Run lint, composition checks, media decode and workflow CI. Inspect actual frames and watch representative videos before marking a batch visually accepted.
8. Keep assets unapproved until explicit review; do not enable production use by default.
9. Merge each batch only after CI and visual acceptance. Do not bundle unfinished batches into a single giant merge.

### Status
- Batch 1 files and preview/test compositions exist; first full CI run passed. Contact-sheet review found a walk-scene layout collision (character intersects tree). Corrected scene layout is being rerun. Articulation and planted-foot quality remain an explicit acceptance gate, not yet claimed complete.
- Batches 2–12 are a planned inventory, not implemented assets. Their entries must not be marked complete or production-approved.
