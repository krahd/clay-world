# Dog: original drawing sculpt study — 12 December 2026

This candidate changes the actual native Three.js rest mesh and all twenty skeletal pivots with the same smooth side-view displacement. The seven original meshes and their topology are retained. Eye clusters are reduced in scale and positioned against the body, rather than replaced by an invented cartoon face. The input drawing is the independently recovered 2732 × 2048 Untitled_Artwork(1).png, SHA256 a9d15c156fdc474275d99327c68e602018add369e9a6f8b9fe73e0442af3edaa. Full binary preservation is still pending; the separate reproducible silhouette study is on research main at e7960f69289e0ed035fff88fb9a9e4e8a6ecc6c2.

The hand-selected 39 outline correspondences and eight interior constraints define a regularised thin-plate spline. Strength .96, smoothing .009. Numerical side-projection mask IoU improved from .490576 to .795643; minimum sampled Jacobian .157015. These measurements compare a selected orthographic projection to a hand-drawn outline, not a 3D ground truth or an aesthetic acceptance threshold.

The locally executed native r170 rig harness used the same candidate map and actual geometry/skin algorithm:
- 7,068 body vertices, 20 bones, seven meshes, zero new degenerate rest triangles.
- Rest triangle area ratio .159145–1.547166 relative to original.
- Bind-pose reconstruction maximum error 2.11e-7 world units.
- 32 gait poses, finite transformed vertices, edge stretch .435225–1.604851 for original edges above .005.
- Both eye whites extend past the body side ray intersection; pupil extends beyond the white.
- Tests in tests/dog-sculpt.mjs extract the exact candidate build geometry and rig rather than replaying a substitute renderer.

Art decisions not specified by the original drawing: two side eyes in 3D (both much smaller), retain the golden clay material, preserve original depth, and carry the hand-derived displacement into the anatomical pivots. This is a controlled candidate, not yet an accepted visual improvement. It is stacked on the physical-play candidate f012a17303e55d4f804ed084f53ef6a71e79d80e. Do not promote it to the canonical owner until exact source/build/rig tests, real offline browser interaction, and actual character screenshots pass. Review the dog in side, front and oblique views, including its gait. In particular, the source tail's gesture and the dog's narrow torso should not be lost in a frontal view.
