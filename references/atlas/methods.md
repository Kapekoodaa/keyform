# How will it move?

Choose the smallest technique that can show the change. Use elapsed seconds for offline animation, an explicit playhead for interactive work and a fixed time step for dynamics. For a loop render frames 0 through N−1 at phase i/N. Compare frame N to frame zero in a separate test. Check velocity across the seam too.

| Method | Implementation | Check |
| --- | --- | --- |
| Hard cut | Align the outgoing focal point with the next subject. Cut on an action, sound or intentional change of thought. | Step ±2 frames to detect accidental repeats and gaps. |
| Match cut | Overlay the two shots at 50%. Match scale, direction, shape or gaze, then cut at the strongest correspondence. | The eye finds the new subject instantly. |
| J and L cuts | Start the next audio before the picture or carry previous audio into the next shot. Preserve room tone on both sides. | No clipped consonants or unintended speaker ambiguity. |
| Montage | Pick one recurring anchor. Alternate wide, medium and detail with a length pattern such as 24, 16, 16, 32 frames at 24 fps. | Remove an insert if it adds no new information. |
| Split screen | Match horizons, time bases and subject scale. Animate a common divider to change emphasis. | Compare events at identical timestamps when simultaneity matters. |
| Mask wipe | Derive the reveal from a passing object or meaningful edge. Extend the mask beyond the image by its feather and blur radius. | Sweep over black and white to catch thin gaps. |
| Whip pan | Accelerate out, swap shots at peak directional blur, decelerate along the same vector. Match horizon and average brightness. | The move has a clear destination and avoids disorienting reversals. |
| Continuous camera | Parent elements in one space. For camera scale s, keep world anchor a at screen point b by translating b−s×a. Include rotation when present. | Inspect the anchor at the midpoint and endpoints. |
| Dolly zoom | Move the camera along the lens axis and keep focal length divided by subject distance constant. Provide real near and far geometry. | Subject height stays stable while background perspective changes. |
| Multiplane | Separate foreground, subject and background. Fill holes before moving. For a lateral camera offset use displacement proportional to inverse depth. | Extreme travel reveals no duplicated edges. |
| Path following | Sample a curve, accumulate segment lengths, invert distance with a lookup table and estimate heading from neighboring points. | Speed is steady through tight bends and heading unwraps across ±π. |
| Shape morph | Match winding, hole structure and starting landmark. Resample contours by arc length. Add intermediate shapes for drastic changes. | Check 25%, 50%, 75% for bow ties or disappearing holes. |
| Stroke reveal | Measure each path length L. Animate dash offset from L to zero with dash length L. Delay branches until the parent reaches them. | Round caps do not leave dots during the hidden state. |
| Spring | For a critically damped unit step use 1−(1+ωt)exp(−ωt), with ω≈5.83/T for 98% settled by T. Preserve velocity on retarget. | Clamp progress indicators to valid values. Test rapid reversals. |
| Pendulum | Place the hinge first. For small angles use period 2π√(length/gravity) in coherent units and add decay to the angle. | The tip traces an arc and the pivot stays fixed. |
| Bounce | Advance the center with y=y₀+vt+gt²/2. Solve contact at floor minus radius, invert speed with restitution below one and integrate leftover time. | Height decreases without penetrating the floor. Stop tiny bounces. |
| Squash and stretch | Set longitudinal scale s around contact. In 2D use transverse 1/s for constant area. In 3D use 1/√s on each transverse axis. | The planted point stays still throughout compression. |
| Frame by frame | Thumbnail key poses, draw breakdowns defining arcs, then insert in-betweens where spacing demands them. Hold drawings for two frames at 24 fps when useful. | Review silhouette and exposure separately from clean lines. |
| Puppet rig | Place pivots at joints, overlap hidden segments, parent torso to pelvis and use IK for planted limbs. Offset secondary drag. | Joint seams stay closed and feet remain in world space. |
| Walk cycle | Block contact, down, passing and up at quarter-stride intervals, mirror for the other foot, counter-rotate shoulders. Match root travel to stride. | Measure heel displacement during stance and remove sliding. |
| Lip sync | Mark closures for M, B, P, rounded vowels and jaw openings on final audio. Blend neighboring sounds. Place expression changes on meaning. | Review at full speed with dialogue and then muted. |
| Rotoscope | Split shapes by body part and depth. Key extremes before in-betweens. Track rigid motion first, refine deforming contours second. | Inspect hair, fingers and blur over contrasting backdrops. |
| Stop motion | Lock camera, exposure, focus and white balance. Capture a clean plate and use onion skinning for spacing. Stabilize only accidental drift. | Compare consecutive still areas for flicker and rig shadows. |
| Time remap | Draw source time versus output time. Integrate desired speed to obtain source timestamps. Choose frame hold, blend or optical flow by material. | Check duplicated limbs, rolling shutters and speech sync. |
| Planar tracking | Track a textured region on one plane. Solve a homography using four or more well-spaced correspondences. Composite below reflections and hands. | Reproject an independent landmark at the hardest angle. |
| Camera solve | Undistort, track stationary features at varied depth, solve camera, set floor and scale, insert a test cube, then redistort the composite. | Test sliding on distant and nearby points. Pure rotation cannot recover depth. |
| Chroma key | Pull a firm core and separate soft edge matte. Despill where needed and restore edge color from subject or environment. | Check gray hair, translucent fabric and compression blocks. |
| Particle system | Seed per particle. Derive birth, lifetime and position from time or cache a fixed-step simulation. Fade births and retirements. | Seeking to the same time yields the same arrangement. |
| Flocking | Sum limited steering for separation, alignment and cohesion using a spatial grid. Update all agents from the previous state. | Shuffle iteration order to detect directional bias. |
| Noise field | Sample a continuous field in space and time. For a loop feed sin and cos of phase as time coordinates. Integrate flow only if trajectories should persist. | Matching field endpoints alone do not guarantee matching particle positions. |
| Metaballs | Sum smooth radial fields. Extract an isocontour with marching squares or cubes. Adjust threshold near mergers. | Test thin necks, saddle cases and contour popping. |
| Shader | Normalize coordinates by the shorter image dimension. Use signed distances for geometry and derivative-based edge smoothing where supported. | Test another resolution and time source before export. |
| Audio reactive | Convert PCM to float. Compute windowed RMS and spectral change at picture timestamps. Normalize robustly and use separate attack and release. | Silence settles, a single impulse moves once and the last event stays in sync. |
| 3D object | Block with primitives at real scale. Bevel light-catching edges, set roughness before reflections, then add a large key, fill and edge separation as needed. | Rotate a gray test material through the path to diagnose geometry before shading. |
| 3D dynamics | Set units and collision proxies, choose fixed substeps so the fastest object moves less than its thinnest collider, bake the approved range. | Scrub through impact and compare cached frames across renders. |
| Cloth and hair | Pin roots or seams, animate the driver, allow preroll, simulate collisions and cache before camera polish. | Inspect fast turns, self-intersections and the first visible frame. |
| Fluid and smoke | Block emitter and domain at low resolution, include preroll and boundary clearance, then cache high detail at final timing. | Check dissipation, cropped plumes and frame-to-frame density. |
| Volumetric light | Use a bounded medium and shape the beam with occluders. Begin with low density and raise samples in the darkest moving region. | Check temporal noise and loss of silhouette. |
| Pixel displacement | Use a neutral-centered map with signed offsets in pixels. Pad source edges, displace color and alpha together. | Inspect fine text and frame borders at maximum displacement. |
| Variable type | Inspect font axes and limits. Interpolate supported values, measure each run after variation and preserve a chosen baseline or center. | No clipped accents, reflow or fallback font. |
| Procedural geometry | Define a base primitive, repeat along a parameter, then animate phase or a field with stable indices. Sort by depth or use a depth buffer. | Test seam, intersections and aliasing at smallest scale. |
| Scroll linked | Compute progress from a measured scroll interval, clamp it and recalculate after layout changes. Derive poses directly from progress. | Jump, reverse, resize and navigate by keyboard without losing content. |
| State machine | Specify state, event, guard, next state and interrupt rule. Start from the currently displayed pose on interruption. Ignore stale asynchronous completions. | Test fast double input, cancellation and reduced motion. |
