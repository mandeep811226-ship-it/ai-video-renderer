# Animated scene format

The motion engine adds time-based vector layers to ordinary renderer scenes.
Existing jobs with no `visuals` remain valid and continue through the legacy
card renderer. Add `visuals` to a scene to render it as a moving composition.

## Visual objects

Each object is an independently timed layer:

```json
{
  "type": "plant",
  "x": 0.50,
  "y": 0.84,
  "size": 0.42,
  "start": 0.3,
  "duration": 2.8,
  "motion": "grow",
  "color": "#56C271"
}
```

- `x`, `y`, `x2`, and `y2` are normalized positions from 0 to 1.
- `start` is the entrance time in seconds.
- `duration` is the entrance/growth time, not the total lifetime.
- `motion` may be `pop`, `grow`, `pulse`, `rise`, `float`, `slide`, `orbit`, `breathe`, `sway`, `drift`, `fall`, or `spring`.
- Optional integer `seed` gives repeated objects stable, different motion phases. It is deterministic across renders.
- Up to 24 visual objects and 12 callouts are accepted per scene.

Supported object types:

| Type | Rendering |
|---|---|
| `sun` | Rotating rays and a softly glowing sun disk |
| `plant` | Stem growth, unfolding leaves and gentle sway |
| `leaf` | Leaf silhouette and central vein |
| `droplet` | Water drop travelling upward |
| `co2`, `oxygen`, `bubble` | Labelled floating gas bubbles |
| `glucose` | Glucose hexagon |
| `chloroplast` | Chloroplast with internal grana |
| `molecule` | Rotating atom/bond diagram |
| `arrow` | Animated directional connector |
| `particle` | Floating accent particle |
| `label` | Animated text label |

## Sequential captions

Callouts have their own timeline and reveal with a typewriter entrance:

```json
{
  "text": "Oxygen bubbles out into the air",
  "start": 2.6,
  "end": 4.9,
  "x": 0.5,
  "y": 0.9
}
```

Keep one short idea visible at a time. Captions should clarify the visual,
not narrate every word.

## Photosynthesis direction

A good 4-scene treatment should tell the process visually:

1. Sunlight lands on a leaf as the plant grows.
2. CO2 enters from the air while water rises from the roots.
3. The chloroplast converts light energy; glucose forms and oxygen appears.
4. Glucose supports plant growth while oxygen bubbles move into the air.

The demo in `jobs/photosynthesis_motion_demo.json` exercises all of these object types.

## Rendering model

The renderer evaluates the scene at explicit timestamps and pipes RGB frames
to FFmpeg. This keeps the scene reproducible and seekable without requiring a
browser runtime or external video model. Static-card jobs remain backward
compatible. Every final render still passes the MP4/audio stream and loudness
checks, and the manifest records animated scene, visual and callout counts.


## Choreography principles

- Every frame is evaluated from absolute scene time; seeking to a timestamp must not depend on previously rendered frames.
- Use a clear primary action. Secondary motion should support it, not compete with it.
- Give repeated particles stable, varied phases rather than synchronising them.
- Use continuous motion for living movement and deliberate ease/settle for arrivals.
- Use spring overshoot sparingly; precise movement should settle cleanly.
- Preserve continuity when the same object carries meaning between moments.
- Give the opening frame a meaningful visual; avoid empty fades.
- Vary shot scale, movement speed, and visual density between sections rather than repeating one animation pattern.
- A still hold is intentional only when the viewer needs time to read or understand.

The detailed motion primitives live in `scripts/motion_rules.py`; the distilled implementation principles and source attribution are in `MOTION_RULES.md`.


## Generic procedural visual library

The generic visual layer extends the biology proof-of-concept with reusable primitives:
- `shape`: circle, ellipse, rectangle, rounded rectangle, triangle, hexagon, line, and diamond;
- `gear`: a rotating mechanical gear with a centre bore;
- `bar_chart`: up to eight non-negative data values, animated from the baseline.

These are parameterized vector components, not topic-specific AI-generated pictures. The component registry is in `assets/registry.json`. The cross-domain sample in `jobs/generic_visual_library_demo.json` demonstrates a mechanical system, business chart, and abstract historical sequence. External assets still require provenance and license metadata before use.
