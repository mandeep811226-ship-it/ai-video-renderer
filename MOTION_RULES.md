# Motion rules and director principles

This is our own implementation of reusable motion-design ideas distilled from the public Huashu Motion, Rossark Motion Skill, and Explainroo repositories. We do not copy their runtime, templates, editor, or proprietary-looking creative assets. Their public code/docs are MIT, but that does not grant rights to separately licensed bundled libraries, fonts, model weights, sample media, or artwork.

## Director rules before animation

A renderer cannot rescue a weak visual plan. The scene plan should identify:
- the single idea the viewer should remember;
- the message shape: claim, workflow, mechanism, evidence, list, transformation, story, or showcase;
- the intended viewing surface and aspect ratio;
- real material and factual provenance for every product-specific image, number, interface element, or claim;
- whether the film is muted-first or sound-led;
- the primary action in each scene and what changes from beginning to end.

Choose visual language from the message, not from a default template:
- mechanism → continuous transformation, system diagram, persistent colour identity;
- workflow → show the actual action and result;
- evidence → readable chart/data story, not flashing numbers;
- transformation → morph or carry the same object between states;
- story → character or scene acting with a clear goal and payoff;
- claim → strong typography, a symbolic object, or a visual reveal.

## Motion and acting principles

1. One clock and one timeline: every property is a pure function of absolute scene time.
2. Real pivots: sway/rotation should be around the joint or attachment point that causes the movement.
3. Follow-through: secondary parts settle after the main body; do not synchronise every part.
4. Continuous flow: use smooth interpolation through acting poses when movement should not stop at every key.
5. Stable variation: repeated objects use deterministic seeded phase offsets, never process-randomized hashes.
6. Restrained idle life: breathe, drift, and sway are small supporting movements, not constant spectacle.
7. Motion semantics: pop = emphasis; grow = construction; rise = lift; fall = gravity; orbit = stable centre; spring = physical settle.
8. Contrast: vary scale, speed, density, camera and holds across sections. Fast everywhere is as flat as slow everywhere.
9. Continuity: preserve object identity through a morph, shared element, match move, or camera travel when it helps comprehension.
10. Sound cue landing: the visible result should land on the relevant narration word or sound beat, not merely begin at that time.
11. Frame zero matters: the first frame should establish a subject or purposeful motif.
12. Holds have a job: a still frame is useful when the viewer is reading or understanding; otherwise it is dead time.

## Rhythm planning principles

The director should plan an energy curve before choosing cuts:
- hook: meaningful visual event early;
- build: add one clearly identifiable layer or action at a time;
- burst: use denser events only when the message and soundtrack support it;
- hero moment: give the key insight or result a clear landing;
- resolve: reduce density and leave a readable final frame.

A continuous route, montage route, and hybrid route are all valid. Do not hard-code a single cut rate, BPM, or shot duration as a universal rule. Rhythm depends on format, audience, material, narration density, and feedback.

## QA principles

Engineering QA and creative review are separate:
- deterministic frame tests: render the same timestamp twice and compare pixels;
- timeline tests: keyframe interpolation, seek independence, valid event windows;
- render QA: decode, dimensions, frame rate, duration, blank/black frames, first frame, last frame;
- visual QA: contact sheets, safe areas, text overflow, overlap, contrast, motion continuity;
- audio QA: stream presence, silence/clipping, narration timing and cue alignment;
- human review: watch the exported MP4 with sound; record timecode, defect, severity, and whether the entire film was reviewed.

Never claim a visual or audio check passed if only metadata or still images were inspected.

## Implemented primitives and behaviours

`scripts/motion_rules.py` implements:
- easing: `ease_in`, `ease_out`, `ease_in_out`;
- interpolation: `track` and monotone cubic `flow`;
- events: `segment`;
- periodic motion: `wave`, `loop`, `bell`;
- repeatable variation: `seeded`;
- damped spring: `spring`.

The renderer supports `pop`, `grow`, `pulse`, `rise`, `float`, `slide`, `orbit`, `breathe`, `sway`, `drift`, `fall`, and `spring`. Job validation rejects unknown behaviours and non-integer seeds.

## Reference repositories and licensing cautions

- [Huashu Motion](https://github.com/alchaincyf/huashu-motion): director, rhythm, motion languages, deterministic paused timeline, contact-sheet and dead-time QA. Its repository is MIT; bundled GSAP has a separate license, fonts are OFL, and specific character artwork is not generally reusable.
- [Rossark Motion Skill](https://github.com/rossark0/rossark-motion-skill): one shared clock, continuous flow, pivots, follow-through, idle life, seeded variation, contact sheets and edge tracking. Its templates target React Native and SwiftUI; we implement equivalent concepts natively in Python.
- [Explainroo](https://github.com/vincentsch/explainroo): narration-word timing, captions, MathJax, camera-led scenes and visual/speech QA. Its project is MIT; dependencies, optional model files and fonts retain their own terms.

## Explicit non-adoptions in this phase

No Huashu CLI/editor, GSAP runtime, music catalogue, fonts, or demo assets are copied. No Rossark SwiftUI/React Native code is imported. No Explainroo engine or model is bundled. Browser-renderer migration remains a benchmark decision, not an assumption.
