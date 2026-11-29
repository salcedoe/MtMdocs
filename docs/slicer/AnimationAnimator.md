# Animations: Animate with Keyframes

The **Animator** module (SlicerMorph extension) makes smooth animations from **keyframes**. You set up the scene at a few moments in time, and Animator fills in every frame between them. It blends:

- the **camera** (so the body turns or the view zooms),
- the **volume rendering** (so the skin can fade away to the skeleton),
- the **opacity** of segmentations and models (so your structures can fade in),
- the **crop box** of the volume rendering.

In this exercise you make a 14-second animation: the body turns once, the skin fades to the skeleton, and the segmentation fades in.

![Four frames from the animation: front, side, skeleton, segmentation](images/anim-animator-keyframes.jpg)

!!! note "Before you start"

    Do the [Setup](AnimationSetup.md) and [Prepare the Scene](AnimationScene.md) first. The MtM animation script must be loaded.

## Plan the keyframes

| Time | Label | What you set before you capture it |
|---|---|---|
| 0 s | Front | Front view, CT-Cardiac rendering, segmentation at opacity 0 |
| 2 s | Left | `mtm_turn(90)` |
| 4 s | Back | `mtm_turn(90)` |
| 6 s | Right | `mtm_turn(90)` |
| 8 s | Front again | `mtm_turn(90)` |
| 10 s | Skeleton | Volume Rendering preset **CT-AAA** |
| 12 s | Organs | Segmentation opacity 1, rendering faded out |
| 14 s | Hold | Nothing: the last view stays on screen |

!!! warning "Turn at most 90° between keyframes"

    Animator turns the camera the **short way** between two keyframes. Front to back is 180°, so it can't tell which way to go. Keyframes every 90° make one smooth, full turn.

## Set up the segmentation

Visibility can't fade, but opacity can. So keep your segmentation visible the whole time, and fade its opacity.

1. Open the **Segmentations** module, and select your segmentation.
2. Under **Display**, make sure it shows in 3D, and set **Opacity** to `0`.

## Lock the view size

What you see in the 3D view is exactly what Animator records. In the Python console, type:

```python
mtm_lock()
```

The 3D view moves into its own window, locked at **1280 × 720**. (This is the same as **Undock 3D Viewer** and **Viewer Size** in Animator's **Output Viewer Setup** panel.) 1280 × 720 fits on any laptop screen; a bigger size can be cut off on a small screen.

Then `mtm_setup()` again if the view moved, and `mtm_zoom(...)` until the body fills the window.

## Create the animation

1. Open the **Animator** module (**SlicerMorph** › **Utilities** › **Animator**, or search for `Animator`).
2. **Animation Parameters** › **Animation Node:** choose **Create new Animation**.
3. Click **Create Snapshot Timeline**. The snapshot editor opens next to the 3D view.
4. Set **Timeline span** to `14` seconds.
5. Check what Animator will fade: open **Advanced (camera / volume property)** in the editor. **Animated VolumeProperty** must be your rendering, named after its preset (e.g. **CT-Cardiac**). If it shows something else, see **The rendering doesn't fade** below.

!!! warning "Turn the volume rendering on first"

    Animator picks the volume rendering to animate when you click **Create Snapshot Timeline**. If the rendering is off at that moment, or your scene has more than one volume rendering, the skin-to-skeleton fade won't work. `mtm_setup()` and `mtm_lock()` make sure the rendering you see is the one Animator picks, so run one of them (again) right before you create the timeline.

## Capture the keyframes

For each row of the plan:

1. Set up the scene (turn the view, change the preset, change the opacity).
2. Click **Capture current state → new keyframe**.
3. In the keyframe's settings, type its **Label** and its **Time** (Animator guesses a time; change it to the one in the plan).

In detail:

1. **Front (0 s):** capture the view from `mtm_setup()`.
2. **Left, Back, Right, Front again (2, 4, 6, 8 s):** before each one, type `mtm_turn(90)` in the console, then capture.
3. **Skeleton (10 s):** in **Volume Rendering**, change the **Preset** to **CT-AAA**. Capture. Animator blends the two presets, so the skin fades away between 8 and 10 s.
4. **Organs (12 s):** in **Segmentations**, set **Opacity** to `1`. In **Volume Rendering**, drag **Shift** all the way to the right, until the skeleton almost disappears. Capture.
5. **Hold (14 s):** capture again without changing anything.

Check your work: drag the **Time** slider in the editor. The 3D view shows the scene at that time.

!!! tip "Fix a keyframe"

    Select its thumbnail, set the scene up again, and click **Replace selected from current state**. To change a keyframe's time, type a new **Time**, or drag its thumbnail along the timeline. Right-click a thumbnail to delete it.

## Export

1. Open the **Export** panel at the bottom of the Animator module.
2. **Video format:** **H.264 (high-quality)**.
3. **Output file:** click it, go to **Documents › MtM Animations**, and type a name, e.g. `animator`.
4. Click **Export**. Animator records 60 frames per second, so a 14-second animation is 840 frames: give it a minute or two.

Save the scene afterwards (`.mrb`): the animation and its keyframes are saved with it.

When you're done, `mtm_unlock()` puts the 3D view back in the main window.

!!! question "The rendering doesn't fade: the whole animation shows the skeleton"

    Animator is animating a different volume rendering (a hidden one, e.g. from a cropped copy of your scan), so the one you see just keeps its last preset. Your keyframes stored the wrong renderings, so start the timeline again:

    1. Close the snapshot editor.
    2. In **Volume Rendering**, set the preset back to **CT-Cardiac**, and type `mtm_setup()` (it makes sure Animator picks the rendering you see).
    3. In Animator, **Animation Node** › **Create new Animation**, then **Create Snapshot Timeline**, check **Animated VolumeProperty** (step 5 above), and capture the keyframes again. `mtm_turn(90)` makes this quick.

!!! note "Export says ffmpeg is missing"

    Run `mtm_setup()` once in this Slicer session: it finds ffmpeg and tells Slicer where it is. On a Mac, ffmpeg must be installed first (see [Setup](AnimationSetup.md)).

Next: add standard clips with the script ([Quick Clips](AnimationClips.md)), or go straight to [Edit and Upload](AnimationEdit.md).

More: the [Animator documentation](https://github.com/SlicerMorph/SlicerMorph/tree/master/Docs/Animator) and [tutorial](https://github.com/SlicerMorph/Tutorials/tree/main/Animator).
