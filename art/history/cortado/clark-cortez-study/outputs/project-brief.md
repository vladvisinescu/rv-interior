# 1965 Clark Cortez exterior modeling brief

Create a faithful exterior model with convincing materials and restrained studio renders. The user has locked the fully upgraded faded-orange/cream and faded-plum/lavender designs; use [Approved Cortez designs](approved-designs.md) as the current visual target and preserve the reference body underneath the modifications. The subject is the specific [Soul of a Seeker 1965 Cortez](https://soulofaseeker.com/our-1965-clark-cortez/) originally selected in the chat “Choose a Nomad-style vehicle”. Its exterior photo set establishes the baseline; the original reference is resolved.

## Vehicle and appearance

Use the vehicle as photographed around its purchase in 2019. The [owners’ introduction](https://soulofaseeker.com/2019/07/15/welcome-to-our-new-home-a-1965-clark-cortez/) identifies previous repainting and mechanical changes. A faithful model of this example therefore differs from a verified factory restoration. Begin with its photographed paint divisions and fittings, with clean materials for shape review; add observed wear as a separate material pass.

## Dimensions and proportions

The [owners’ specifications](https://soulofaseeker.com/our-1965-clark-cortez/) report these dimensions for their vehicle. They are documented owner figures, not verified factory drawings. Metric values are exact unit conversions; they do not imply measurement precision.

| Measurement | Reported | Metric |
|---|---|---|
| Overall length | 18 ft 5 in | 5.6134 m |
| Body width excluding mirrors | 7 ft 8 in | 2.3368 m |
| Overall width | 9 ft 2 in | 2.7940 m |
| Overall height | 7 ft 10 in | 2.3876 m |
| Wheelbase | 10 ft | 3.0480 m |

Derived wheelbase/length is 0.543; length/body width is 2.40. Use these as proportion checks. Confirm whether height includes roof equipment and which attachments define overall length before setting the shell bounds. Overhang split, tire diameter, track, corner radii and panel thickness remain estimates to establish from matched photographs.

## Exterior features to preserve

These are visual observations of the linked photographs, not measured geometry.

| Area | Modeling direction | Reference |
|---|---|---|
| Silhouette | Low rectangular body, rounded roof shoulders and corners, shallow roof crown, projecting front brow. Keep broad panels visually flat. | [Driver side](https://soulofaseeker.com/wp-content/uploads/2019/07/Outside3.jpg) |
| Cab and front | Two main windshield panes with a center divider and distinct corner glass; twin wipers; four round headlights in paired bright housings; amber lamps below; central mesh grille and bumper opening. | [Front](https://soulofaseeker.com/wp-content/uploads/2019/07/Outside2.jpg) |
| Windows and doors | Rounded window frames, horizontal sliding living window, framed cab glass and cab door following the front wheel opening. Place each side independently. | [Front three quarter](https://soulofaseeker.com/wp-content/uploads/2019/07/Outside.jpg) |
| Rear | Offset entrance with tall divided window, spare at viewer left, paired circular lamps across the pale band, interrupted bumper and folding step. | [Rear](https://soulofaseeker.com/wp-content/uploads/2019/07/Outside5.jpg) |
| Passenger side and roof | Match visible service hatches, louvers and roof equipment; retain uncertainty for obscured roof positions. | [Rear three quarter](https://soulofaseeker.com/wp-content/uploads/2019/07/Outside6.jpg) |

## Modeling and render sequence

1. Establish meter units, ground plane, body centerline and axle centers. Use X across the body, Y along its length with the front toward negative Y, and Z up.
2. Block out shell, wheels, roof brow, glass openings and rear entrance. Compare front, rear and both sides against this one photo set. Match perspective before judging dimensions from image pixels.
3. Refine roof shoulders, cab planes, arches and window seals. Build glass, trim, lights, bumpers, doors and service fittings as separate objects. Keep wheel and door clearances visible.
4. Add paint, rubber, painted steel, bright trim and glass. Use restrained roughness variation; retain sufficient cab detail to support views through the glass.
5. Produce front and rear three-quarter renders, both side elevations, front/rear views and one elevated roof view. Review the silhouette in neutral lighting before a scenic render.

The first review should establish recognizable proportions, window layout and front/rear character. Detailed underbody and interior work can follow only if useful to the selected render views.

## Project boundary and next step

A standalone modeling script and light/dark concept illustrations are prepared in `modeling/` and `concepts/`. The script has passed Python syntax and dry-run parameter checks. No Blender model or Blender render has been created. Blender remains reserved until fresh availability is given; preserve any unsaved live scene before later opening this project. Existing RV assets and game work remain separate. The next step is a standalone proportion blockout in this workspace.

## Approved customization

The light variant uses faded orange with cream accents; the dark variant uses faded plum with lavender and aged ivory accents. Both retain the armor, window guards, winch bumper and equipped roof shown in the approved images. Earlier colors are superseded. Keep the basic timber barricades as a separate earlier configuration.

The existing script is a preliminary body blockout. Its palette presets have been aligned approximately, but full upgrade geometry remains pending. The user will announce Blender availability; do not poll or launch Blender meanwhile.

## Model quality target

The user sets KI5 vehicles as the practical quality benchmark, with no requirement for perfection. Aim for convincing proportions, clean consistent paint and materials, readable glazing and lights, well-fitted wheels and arches, sensible panel gaps and hinges, and roof equipment that appears properly mounted. Prioritize the overall impression and details visible at normal viewing distance; spend close-up detail effort where it changes the result. Review geometry and materials against an appropriate KI5 example when modeling resumes, without copying its meshes or textures. This benchmark does not authorize game exports, runtime work or access to the live Blender session.

## Current Nightcap Blender pass

The user released Blender for the darker variant first. The original detailed first pass is saved in [Cortado Nightcap HD](nightcap-hd-v001/Cortado_Nightcap_HD.blend). Read [the review notes](nightcap-hd-v001/README.md) and model-review.json for current scope. It remains an editable first review toward the KI5 quality target; no game work was performed. The latest Blender authorization supersedes the earlier hold statements above.

## Current Nightcap Blender pass

The user released Blender for the darker variant first. The original detailed first pass is saved in [Cortado Nightcap HD](nightcap-hd-v001/Cortado_Nightcap_HD.blend). Read [the review notes](nightcap-hd-v001/README.md) and model-review.json for current scope. It remains an editable first review toward the KI5 quality target; no game work was performed. The latest Blender authorization supersedes the earlier hold statements above.

Current dark model: [Nightcap with charcoal roof equipment](nightcap-hd-v002-dark-roof/Cortado_Nightcap_HD.blend). The earlier first render/check pass is preserved in nightcap-hd-v001.
