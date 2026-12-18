---
name: create-location-sheet
description: Generate or revise a multi-angle location reference sheet for GenAI film, animation, storyboards and image production. Use for environment sheets, location turnarounds, hojas de locación, consistent sets, and clean background plates across camera angles.
---

# Create Location Sheet

Produce one reusable 16:9 environment reference board per location and lighting state. Separate permanent set geometry from actors, action and temporary dressing. Preserve the requested visual style. Follow supplied references over defaults.

## Establish continuity

Inspect supplied images. Identify the hero landmark, camera side, horizon, light sources, weather, surface condition, materials and three to six recognizable anchors. Describe relationships from a fixed viewpoint or in world coordinates. Record exact signage. Keep asymmetrical details on the correct physical side even when their screen position changes. Infer missing details consistently for fictional sets. Ask only when conflicting references materially change the set. Avoid implying surveyed accuracy from invented views.

For example, facing a cafe from across the street, place the entrance to the right of one arched window, the hydrant near the left jamb at the curb, a sofa behind the glass, and a fire escape above the awning. Keep the crosswalk at the same intersection. Move the camera between panels while keeping this layout fixed. Replace these elements with the actual subject for other locations.

## Render

Use an available image generator with the supplied references. If asked for a prompt only or if rendering is unavailable, deliver a fully populated prompt and identify any rendering limitation. Adapt the following template before submitting. Replace all brackets, including lens choices where appropriate. These are visual guides, not measured camera metadata.

```text
Create one high-resolution 16:9 production location reference sheet titled "[PLACE] / [LIGHTING STATE]" in [STYLE]. Depict exactly the same physical set in every panel. [FIXED SPATIAL RELATIONSHIPS AND SIGN TEXT]. Maintain [LIGHT DIRECTION, SOURCE COLORS, TIME, WEATHER, MATERIALS AND SURFACE STATE]. Clean plates with no people, human reflections, temporary traffic or action. Retain permanent furnishings and story props [LIST].

Use a wide hero image across the upper 60 percent and four aligned panels in the middle and a technical strip below. Thin gutters, legible labels outside important imagery and a compact palette sampled visually from the scene. Put these labels on the sheet.
A  MASTER WIDE / 28 mm: [ESTABLISHING VIEW]. Show foreground, routes through the set, focal landmark and background. Leave room for actors.
B  FRONT / 50 mm: [FRONTAL CAMERA POSITION]. Show the landmark and its neighboring anchors clearly.
C  SIDE / 35 mm: [OFFSET CAMERA POSITION AND LOOK DIRECTION]. Reveal depth and parallax with at least two shared anchors. Do not mirror the set.
D  REVERSE / 35 mm: From [THRESHOLD] look away from the landmark toward [OPPOSITE SET]. Include a foreground edge for orientation.
E  DETAIL / 85 mm: [SIGNATURE FEATURE]. Show the exact materials, lettering or prop seen in A at close range.
Reserve the upper right for a labeled overhead site plan showing walls, openings, paths, camera cones A-D and scale cues. Match their actual sightlines. Number the four strongest anchors on A. Add dimension lines on B if supported. Bottom strip: isolated hero props, surface studies, palette, two matched lighting thumbnails. Identify the master state. Keep all production annotations outside the scene except fine leader lines.
Print the footer "LOCK: GEOMETRY • SIGNAGE • LIGHTING | CLEAN PLATE • NO CAST | GENERATE ONE ANGLE ONLY". The final phrase is guidance for later scene generation. This board must show all five views.
```

For interiors, use entrances, walls, windows, furniture and sightlines. For landscapes, use terrain, paths, vegetation and skyline. Adapt labels to the subject. For time or weather variants, reuse the approved master and vary only the requested conditions. Keep any floor plan explicitly schematic unless measurements are provided.

## Build the technical panels

Create the following information at the same level of detail as the camera views. Keep large pictorial references legible. If a dense board fails legibility, retain the master and all five shots on page one and move the technical panels to a matching second sheet. Never silently discard continuity information.

### Spatial plan and blocking

1. Establish a local origin at the principal entrance or another fixed landmark. Choose a forward axis and mark it on the plan. Show the full footprint visible to the camera, including any foreground obstructions.
2. Draw permanent boundaries, openings, level changes and major props from above. Mark off-camera extensions as inferred. Use a known dimension when available. Label invented dimensions APPROX and mark the diagram SCHEMATIC. Omit unsupported measurements for real sites.
3. Mark each camera position at the narrow end of its viewing cone. A sees the whole playable area. B faces the principal surface squarely. C looks along the approach. D stands at the entrance looking outward. E targets a detail and can share a camera mark with a longer lens.
4. Trace a continuous walkable route from entry to action to exit. Mark a pause point, two dialogue positions, foreground cover and one open area for a full-body shot. Keep positions clear of walls and furniture. Represent actors with small floor dots only on the diagram.
5. For a moving camera, draw a distinct camera path and identify which foreground object passes first. Keep the action axis and eye lines consistent through cuts.

### Camera continuity

Record camera ID, physical position, direction, approximate eye height, lens intent, principal subject and visible anchors. Use a normal standing viewpoint unless the brief implies another height. Distinguish camera travel from cropping. Use these checks when composing each view:

| View | Preserve | Verify |
| --- | --- | --- |
| A master | Foreground, action plane, skyline and horizon | Main landmark readable at thumbnail size |
| B elevation | Bay count, trim, doors and scale datum | Straight verticals and consistent proportions |
| C approach | Depth order, pavement seams and curb | Occlusion changes with the camera |
| D reverse | Threshold edges and opposite environment | No duplicated hero facade across the street |
| E insert | Exact lettering, seams, wear and props | Matches the same portion of the master |

### Props, surfaces and light

- Isolate four recognizable assets on neutral ground, showing their contact points, orientation and relative size. Identify fixed versus movable items. Record counts for repeated story props.
- Include four close material samples from the actual set. Preserve grain direction, weathering pattern, gloss and wetness. Keep reflected color distinct from base paint.
- Show six color chips for dominant surface, secondary finish, accent, key light, shadow and ambient sky. Provide measured HEX values only when sampled or specified. Otherwise show unlabeled chips or descriptive names.
- Separate sky fill, directional key and practical lamps. Record light direction, shadow softness, spill boundaries and reflection sources. Use the same camera and crop for a master and alternate lighting thumbnail. Label alternates explicitly so downstream shots inherit only the chosen state.
- For VFX or animation, separate stable geometry from motion such as rain, steam, leaves, moving reflections or flickering lights. Identify a loopable motion layer and its direction if relevant.

### Distance and generation instructions

Include a compact distance guide on the board or technical page. At extreme wide preserve massing, skyline and color blocks. At street level preserve entrances, usable paths and perspective. At medium distance retain signage and prop relationships. At insert distance resolve texture and exact lettering. Do not invent small text in wide views.

Add readable tags for FIXED ANCHORS, CLEAR ACTION ZONE, CAMERA AXIS, MASTER LIGHT and CLEAN PLATE. Embed this instruction in a dedicated margin:

> Use A for layout. Select one camera and one lighting state. Preserve fixed props, openings, scale, sign text and material finishes. Add cast only in the requested action zone. Omit diagrams, labels and borders from scene output.

## Inspect and deliver

Trace each plan cone against the corresponding image. Check that the reverse originates at the correct physical point, that actors can follow the marked path and that all measured values have a stated basis. Check prop and texture insets against the master. Compare the two lighting thumbnails for unintended structural changes. Verify that the master remains visually dominant. If annotations disagree with the scene, correct the annotation or explicitly flag it as schematic.


Inspect the master and each supporting view at full resolution. Check door and window counts, orientation, prop placement, scale, spelling, reflections, shadows and lighting. Distinguish plausible occlusion from missing geometry. Confirm readable labels, correct panel count and no unintended cast. Correct a defective panel using a targeted edit with the approved master, then recheck. Respect generation limits and report unresolved differences. Never claim exact 3D consistency from a visual check.

Deliver the finished sheet. For downstream scene generation, select the closest panel and use this instruction with the sheet or its crop:

> Render one full-bleed shot from panel [ID]. Preserve the master layout, scale, materials, signage and lighting. Add [CAST AND ACTION] at [POSITION]. Exclude the board, captions, swatches and panel dividers. Keep the set fixed as the camera moves.
