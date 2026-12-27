# Motion rules and choreography

This document records the motion principles implemented in this renderer. The ideas are distilled from public motion-design references; this repository uses its own Python implementation and does not vendor their engine code.

## Core rules

1. **One clock, one timeline.** Every visual property is a pure function of scene time. Rendering frame 90 directly must match frame 90 reached by playback.
2. **Readable hierarchy.** Give the viewer one primary movement at a time. Secondary movement supports it; ambient movement stays subtle.
3. **Use real pivots.** Rotation and sway should be centred on the part that actually turns. Avoid arbitrary whole-object wobble.
4. **Follow-through.** Related parts should not all stop on the same frame. Offset secondary motion slightly after the primary action.
5. **Continuous acting.** Use smooth flow through a sequence of poses when a subject should travel through them; use stop-and-settle tracks for deliberate individual actions.
6. **Phase variation.** Repeated particles and bubbles need stable, different phases so they do not move in lockstep.
7. **Motion has a reason.** Pop for emphasis, grow for construction, fall for gravity, orbit for a stable centre, breathe/sway for life. Do not apply bounce to every object.
8. **Frame zero is designed.** The opening frame should already communicate the subject; do not rely on an empty fade-in.
9. **Sound and motion should meet.** Later audio work should align meaningful movement to narration words, beats, and sound cues.
10. **QA the whole film.** Inspect contact sheets and representative stills, plus checks for blank frames, single-frame pops, dead time, clipped text, and inconsistent timing.

## Implemented primitives

`scripts/motion_rules.py` provides deterministic `track`, monotone `flow`, `segment`, easing curves, `wave`, `loop`, `bell`, stable `seeded` variation, and a closed-form damped `spring`.

New visual behaviours: `breathe`, `sway`, `drift`, `fall`, and `spring`. Existing behaviours remain supported. All are time-based; no wall-clock time or process-randomized hashes are used.

## Source references

- Huashu Motion: public skill contract and README, especially deterministic time-derived frames, one paused timeline, motion-language selection, frame-zero checks, motion-curve and dead-time QA.
- Rossark Motion Skill: public README and motion templates, especially one shared clock, continuous flow through poses, real pivots, follow-through, subtle idle motion, and seeded variation.
- Explainroo: public README and documentation, especially speech-timed visual cues, camera-led explanation, contact-sheet review, and automated visual/speech checks.

## Deliberate non-adoptions

We are not copying the Huashu CLI, editor, GSAP runtime, music library, or templates in this change. We are not importing Rossark's React Native/SwiftUI worklets. We are not replacing the Python/FFmpeg pipeline with Chromium before a measured benchmark. Those are separate architecture decisions.
