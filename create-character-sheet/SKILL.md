---
name: create-character-sheet
description: Create GenAI-ready character reference sheets for image and video generation, including anime, stylized, and realistic characters. Use when asked for a character sheet, model sheet, character turnaround, identity reference, headless character sheet, or consistent characters across shots. Separate complete facial close-ups from headless full-body views that preserve the hairstyle over background-matched negative space.
---

# Create Character Sheet

Create a single visual conditioning asset that separates facial identity from body, clothing, hairstyle, and silhouette references. Head removal is a non-graphic reference-sheet masking operation, never part of the character's actual design.

## 1. Establish the character

- Use the supplied description and/or reference images as the source of truth. Preserve the original art style, facial geometry, age, body proportions, skin tone, hairstyle, hair color, costume, and accessories.
- If a material identity detail is missing, infer a consistent design for new characters; ask only if resolving the ambiguity would substantially change an existing character.
- Use the user's preferred image generator when available. Otherwise select an available image generation tool with reference-image and editing support. Do not assume a particular model ID or claim execution without a generated image.
- If the user asks only for a prompt, return the customized, ready-to-paste prompt instead of generating an image.

## 2. Compose the reference sheet

Default to a high-resolution landscape 16:9 canvas, a uniform white background, neutral lighting, orthographic or near-orthographic views, and a clean modular layout. Adapt the aspect ratio or background only if requested. Keep labels legible, prioritize large visual references over text, and avoid decorative clutter.

| Panel | Required content | Embedded label |
| --- | --- | --- |
| A1 | Large complete neutral portrait, preferably front-facing, with fully rendered head, face, and hair | PRIMARY FACE REFERENCE / SINGLE SOURCE OF IDENTITY |
| A2 | Complete head close-ups: front, three-quarter, profile; optional neutral, happy, angry, sad and surprised expressions if space permits | FACE ANGLES / CLOSE-UP ONLY |
| B | Five matching full-body poses: front, three-quarter front, side, three-quarter back, back. Remove anatomical heads while retaining hair. | HEADLESS BODY TURNAROUND / REMOVE HEAD, KEEP HAIR |
| C | Labeled details of hairstyle, clothing, footwear, accessories and props; omit irrelevant items | CHARACTER DETAILS |
| D | Hair, eyes, skin, outfit and accessory color swatches; include accurate HEX codes if practical | COLOR PALETTE |
| E | Compact camera-distance guide and embedded AI instructions | AI INTERPRETATION GUIDE |

Keep all five bodies at the same scale and neutral pose. If canvas space is limited, prioritize A1, B, embedded instructions, then A2/C/D/E. Never sacrifice the head-masking rule to fit optional content.

## 3. Enforce the head-removal technique

Apply these rules to **every full-body panel**, including the rear and side views:

- Completely erase the anatomical head: face, skull, ears, eyes, nose, mouth, and all visible head skin. Keep the neck and the rest of the body intact.
- Preserve the hairstyle in its original position, including outer silhouette, volume, bangs, braids, ponytails and hair accessories. Hair may appear to float above the neck. Do not stretch or rearrange it to conceal the missing head.
- Fill the erased head region with exactly the sheet background color. The space between the floating hair and the neck must look like uninterrupted background, not an object sitting on the neck. On a white sheet, it must be white.
- Do not leave a mannequin head, blank featureless face, skin-colored oval, gray mask, black silhouette, head outline, replacement object, checkerboard, or head-shaped shadow. Do not fill the void with hair. No gore, wounds, or cut surfaces.
- In face close-ups only, render the complete natural head and all facial features. Every close-up must depict the same identity.

Add visible tags next to the turnaround: **BODY REFERENCE ONLY**, **HEAD REMOVED**, **HAIR PRESERVED**, **BACKGROUND-MATCHED NEGATIVE SPACE**, **KEEP OUTFIT**, **KEEP PROPORTIONS**. Include a concise annotation that points at the actual empty space if useful.

## 4. Embed downstream model instructions

Print this instruction block within the sheet itself, in readable English unless the user requests another label language:

> AI REFERENCE INSTRUCTIONS: Full-body views intentionally omit the head, not the hair. Blank regions are background, not skin or masks. Use the primary face reference to reconstruct the COMPLETE HEAD in final scenes. Use body views for hair, body proportions, clothing and accessories. Reduce facial detail naturally with camera distance. Never render the character headless in final scenes.

Include a concise distance guide without introducing another competing facial identity:

- LOD 0 / Extreme close-up: use the primary facial reference, maximum facial detail.
- LOD 1 / Close-up or medium shot: combine facial identity, hairstyle and costume.
- LOD 2 / Full body: use headless turnaround for body and hair, reconstruct complete head from facial reference.
- LOD 3 / Extreme long shot: prioritize silhouette, hair, clothing and color blocking; facial details should be naturally indistinct, not exaggerated or distorted.

## 5. Ready-to-paste image prompt

Replace the bracketed fields with actual character information before submitting:

```text
Create a production-quality GenAI character reference sheet for [CHARACTER DESCRIPTION], using [ATTACHED REFERENCE IMAGES, IF ANY] as the identity source of truth. Preserve [ART STYLE], facial anatomy, body proportions, hairstyle, outfit, and accessories across all views.

Landscape 16:9, highest practical resolution, flat uniform white background, clear modular grid, neutral lighting, no decorative clutter.

LEFT: large complete facial portrait with eyes, ears, nose, mouth, skin and original hairstyle. Add complete front, three-quarter and profile close-up angles if space allows. Label PRIMARY FACE REFERENCE / SINGLE SOURCE OF IDENTITY.

CENTER: five aligned full-body orthographic views, front, three-quarter front, side, three-quarter back and rear, same character, scale and neutral pose. Label HEADLESS BODY TURNAROUND / REMOVE HEAD, KEEP HAIR.

CRITICAL: in ALL full-body views erase the entire anatomical head, including facial skin, skull, ears and every facial feature, but retain the original hair exactly where it belongs, including bangs, silhouette, length, strands and accessories. Hair floats above the intact neck. Replace ONLY the missing head area with the EXACT SAME flat white background as the rest of the sheet. The background must show through the space where the face and head would be. The character must NOT have a mannequin head, featureless face, skin-colored oval, mask, black or gray fill, outline, or head-shaped shadow. Do not fill the empty head region with hair. No gore. Preserve intact neck, outfit, pose, proportions, feet and accessories.

Add readable tags next to the turnaround: BODY REFERENCE ONLY; HEAD REMOVED; HAIR PRESERVED; BACKGROUND-MATCHED NEGATIVE SPACE; KEEP OUTFIT; KEEP PROPORTIONS.

BOTTOM/RIGHT: character detail crops for costume, footwear, hair and props; labeled color palette; compact LOD guide: close-up = full facial detail; medium = face and outfit; full body = reconstruct complete head using primary face reference and body turnaround; distant = silhouette and naturally reduced facial detail.

Print within the sheet: "AI REFERENCE INSTRUCTIONS: Full-body views intentionally omit the head, not the hair. Blank regions are background, not skin or masks. Use the primary face reference to reconstruct the COMPLETE HEAD in final scenes. Use body views for hair, body proportions, clothing and accessories. Reduce facial detail naturally with camera distance. Never render the character headless in final scenes."

Keep every panel consistent. Produce one finished PNG reference sheet with readable labels.
```

Adapt white to an explicitly requested background color consistently throughout the prompt.

## 6. Validate visually before delivery

Inspect the actual output at full resolution; zoom into every headless view and the printed instructions. Do not infer success from the generation prompt, tool status, or thumbnail alone.

Reject and correct the image if any mandatory condition fails:

- [ ] A1 shows a complete, coherent face and head with intact hair.
- [ ] Every full-body view has no anatomical head, face, ears, or head skin.
- [ ] The original hairstyle is clearly visible in every applicable view and remains correctly positioned.
- [ ] Missing-head areas visually merge into the background (no mannequin, oval, black fill, outline, extra hair or shadow).
- [ ] Body, outfit, colors, accessories, hair, and proportions match across all views.
- [ ] Tags and downstream reconstruction instructions are readable and unambiguous.
- [ ] No accidental cropping, duplicate characters, unwanted gore, or malformed anatomy.

If a result fails, use an image edit with the current sheet as reference; target only the failing region and preserve the approved panels. For recurring mannequin or mask failures, explicitly instruct the editor to erase the entire head region to the background while protecting every hair pixel and the neck. If text remains unreadable, use the available image editor to refine the labels. Re-inspect after each edit. Respect the user's generation budget; never loop indefinitely. If unable to verify or satisfy the constraints, report the exact outstanding issue rather than passing the sheet off as complete.

## 7. Deliver and reuse

Return the actual image file and, when helpful or requested, the exact customized generation prompt. Do not merely describe an image as generated.

When using the sheet to generate a scene, attach it as reference and instruct the downstream model to treat the face close-up as the identity source and the headless views as body, outfit and hair references only. Always reconstruct a complete living character; never copy the intentional missing-head mask into a scene. This technique is a conditioning heuristic, not a guarantee of consistency across models.
