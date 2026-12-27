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
- `motion` may be `pop`, `grow`, `pulse`, `rise`, `float`, `slide`, or `orbit`.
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

The demo in `jobs/current_job.json` exercises all of these object types.

## Rendering model

The renderer evaluates the scene at explicit timestamps and pipes RGB frames
to FFmpeg. This keeps the scene reproducible and seekable without requiring a
browser runtime or external video model. Static-card jobs remain backward
compatible. Every final render still passes the MP4/audio stream and loudness
checks, and the manifest records animated scene, visual and callout counts.
