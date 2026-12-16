# Three.js inside a film page

**Read this only when the user asked for 3D, or agreed to it after you explained why the idea needs it.** By default Manzar builds depth with 2.5D motion graphics (parallax layers, CSS 3D, masks, light), because browser 3D easily looks cheap.

When 3D is agreed, it suits a subject that is physical, glowing or spatial (a product, a logo mark, a material, data as terrain, a network, a space to fly through). `new_film --3d` turns on the built-in Three.js scaffold (a placeholder object hidden by default, dust, network, bloom), wired to the state `S`. Replace the placeholder with the concept's own object; never ship the default sphere just because it is there.

## Rules that keep 3D renderable
- **No clock of its own.** Keep one state object `S` (positions, scale, energy, bloom, camZ…) and tween it with `tl`. `render(t)` reads `S` and `t` only. Then scrubbing, snapshots and frame export stay exact.
- **Seed every random number.** Use a seeded PRNG (mulberry32 in the example). The export runs 3 workers that each load the page. With `Math.random()`, each worker builds a different star field and the film visibly jumps at the worker boundaries.
- **Tone mapping eats saturation.** ACES turns a saturated brand colour pale. For brand-accurate glowing colors, use `NoToneMapping`, keep shader colors below 1.0, and clear to pure `0x000000`. The output pass converts color space, so a "near-black" clear color comes out grey.
- **Bloom is a seasoning.** Use UnrealBloomPass strength 0.5–0.9, radius ~0.5, threshold ~0.35–0.45. Anything stronger turns every bright object into a white blob, and the texture you designed disappears. Check this in a snapshot first.
- `renderer.setPixelRatio(1)` and a fixed 1920×1080 canvas, because the stage handles scaling.
- Put DOM text **above** the canvas (`#dom` after `#gl`). Project 3D points to screen (`vec.project(camera)`) when a DOM element must connect to a 3D object, like the Manzar services beam.

## Recipes
- **Living sphere** (one option, not a default): sphere (160 segments) with a ShaderMaterial. Simplex-noise vertex displacement scales with `uE` (energy). The fragment shader mixes a hot and a deep brand color by a two-octave noise blot mask, plus a fresnel rim. Add a canvas-gradient Sprite halo with additive blending.
- **Data dust:** 1–2k seeded Points with additive blending. Size attenuates with depth, and twinkle is a sine of (t, seed).
- **System network:** nodes seeded on a shell around the hero, with LineSegments to the core and to a neighbour. Reveal with `setDrawRange` driven by `S.netDraw`.
- **Pulse rings:** RingGeometry facing the camera. For each pulse time, scale = 1 + age·k and opacity = 1 − age/life. List the times in one array so they match the voice anchors.
- **Push-through into the hero:** tween `S.camZ` toward the object, flash, then cut to footage or the next world, starting zoomed in and settling. This makes a match cut between the 3D object and the same shape in real footage.
- **GLTF product or logo:** use `GLTFLoader` from `three/addons/loaders/GLTFLoader.js`, and wait for it before setting `OPENER.ready`. Spin it from `t`, not from a clock. For a logo SVG, extrude it with `SVGLoader` plus `ExtrudeGeometry`, with bevel and a MeshPhysicalMaterial.

## When not to use 3D
If the brand is flat, editorial or typographic, CSS 3D (perspective cards, rotateY flips) is enough and renders faster. Never add 3D just to have it; it has to carry the concept.

- **Data as terrain:** a PlaneGeometry displaced by real values (or InstancedMesh bars), a fog-faded grid, and a camera flying low over it; numbers projected to DOM labels.
- **Instanced crowd:** an InstancedMesh of one simple shape (cartons, chips, pins, cells) at seeded positions. Animate formation changes by tweening one `S.form` value 0→1 and lerping per-instance targets in `render`.
