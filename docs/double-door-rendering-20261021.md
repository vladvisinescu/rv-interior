# Double-door character occlusion — 2026-10-21

The two decorative panels `f_rvinterior2_46` and `f_rvinterior2_47` in the Step-Van
cargo room are plain IsoObjects, not interactive IsoDoors. Their default sprite
depth behaves like a billboard and obscures the nearby character. This is
separate from the earlier `rvinterior2x` pack-selection repair.

The narrowly scoped fix assigns both panels the installed game's existing
`preset_depthmaps_01_5` north-wall depth. Vanilla `walls_exterior_house_01_1`
uses the same assignment. No artwork, maps, collision flags, door interactions,
room ownership or cargo objects are replaced. No update callback is added.

Installed Build 42.21.0 `TileDepthTextureAssignmentManager.init/initModData`
reads `mediaFile.common`, so the supported assignment file must be in
`common/media/tileDepthTextureAssignments.txt`; a first restart rejected the
experimental `42/media` location. Live experiments require invalidating the
render chunk cache. Merely adding `attachedN` did not correct the rendering.

Controlled comparisons in the disposable Mac Step-Van room used both panel
centres and their seam. Original rendering hid an arm at y+0.7 and much of the
body at y+0.2; the native north-wall depth corrected the normal standing views.
At the closest wall-intersection probe, a forearm can still intersect the wall's
depth plane; do not claim all poses at every distance are perfect.

An initial probe used `teleportTo` with fractional coordinates. Installed
`IsoGameCharacter.teleportTo(float,float,int)` floors x/y, so that probe actually
placed the character on the wall boundary. Corrected disposable probes used
native position and previous-position setters after teleporting. This discovery
does not change the shipping entry/exit placement in this iteration.

The final fresh launch passed with the common-media assignment and no temporary
helper installed or enabled. The saved character at the right panel remained
visible, including head, torso, arms and legs; ordinary keyboard movement also
worked. Both panels were compared live before that restart. The nearby cardboard
boxes remained intact. The test app was closed normally and its temporary
preferences restored byte-for-byte. The native screenshot and console evidence
are retained under ignored `.local/door-clean-restart-*`.

Mac preview payload checksums are verified after synchronization, without changing
enabled-mod lists. Steam Deck deployment/rendering remains deferred while the
user is playing. Other decorative doors, windows and curtain layering need
separate investigation; this file does not claim to fix them.
