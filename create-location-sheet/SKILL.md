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

Use a wide hero image across the upper 60 percent and three aligned panels below. Thin gutters, legible labels outside important imagery and a compact palette sampled visually from the scene. Put these labels on the sheet.
A  MASTER WIDE / 28 mm: [ESTABLISHING VIEW]. Show foreground, routes through the set, focal landmark and background. Leave room for actors.
B  FRONT / 50 mm: [FRONTAL CAMERA POSITION]. Show the landmark and its neighboring anchors clearly.
C  SIDE / 35 mm: [OFFSET CAMERA POSITION AND LOOK DIRECTION]. Reveal depth and parallax with at least two shared anchors. Do not mirror the set.
D  DETAIL / 85 mm: [SIGNATURE FEATURE]. Show the exact materials, lettering or prop seen in A at close range.
Print the footer "LOCK: GEOMETRY • SIGNAGE • LIGHTING | CLEAN PLATE • NO CAST | GENERATE ONE ANGLE ONLY". The final phrase is guidance for later scene generation. This board must show all four views.
```

For interiors, use entrances, walls, windows, furniture and sightlines. For landscapes, use terrain, paths, vegetation and skyline. Adapt labels to the subject. For time or weather variants, reuse the approved master and vary only the requested conditions. Keep any floor plan explicitly schematic unless measurements are provided.

## Inspect and deliver

Inspect the master and each supporting view at full resolution. Check door and window counts, orientation, prop placement, scale, spelling, reflections, shadows and lighting. Distinguish plausible occlusion from missing geometry. Confirm readable labels, correct panel count and no unintended cast. Correct a defective panel using a targeted edit with the approved master, then recheck. Respect generation limits and report unresolved differences. Never claim exact 3D consistency from a visual check.

Deliver the finished sheet. For downstream scene generation, select the closest panel and use this instruction with the sheet or its crop:

> Render one full-bleed shot from panel [ID]. Preserve the master layout, scale, materials, signage and lighting. Add [CAST AND ACTION] at [POSITION]. Exclude the board, captions, swatches and panel dividers. Keep the set fixed as the camera moves.
