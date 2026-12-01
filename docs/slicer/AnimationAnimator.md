# Animations: Animate with Keyframes

The **Animator** module (SlicerMorph extension) makes smooth animations from **keyframes**. You set up the scene at a few moments in time, and Animator fills in every frame between them. It blends:

- the **camera** (so the body turns or the view zooms),
- the **volume rendering** (so the skin can fade away to the skeleton),
- the **opacity** of segmentations and models (so your structures can fade in),
- the **crop box** of the volume rendering.

In this exercise you make a 14-second animation: the body turns once, the skin fades to the skeleton, and the segmentation fades in. Then, if you like, you add 6 seconds more: an **exploded view**, where every structure flies apart and comes back together.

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

**Optional, but awesome: the exploded view.** Add 6 seconds where every structure flies apart and comes back together. These keyframes replace **Hold (14 s)**, and need models of your segments and a 20-second timeline ([Add the exploded view](#add-the-exploded-view-optional)).

| Time | Label | What you set before you capture it | **After this** |
|---|---|---|---|
| 14 s | Swap | Hide the segmentation, show the **Everything** models (looks identical) | Explode models to next, **Everything**, 10x |
| 16 s | Exploded | Nothing | Hold until next |
| 17 s | Implode | Nothing | Implode models to next, **Everything**, 10x |
| 19 s | Together | Nothing | |
| 20 s | Hold | Nothing: the last view stays on screen | |

## Set up the segmentation

Visibility can't fade, but opacity can. So keep your segmentation visible the whole time, and fade its opacity.

1. Open the **Segmentations** module, and select your segmentation.
2. Under **Display**, make sure it shows in 3D, and set **Opacity** to `0`.

## Lock the view size

What you see in the 3D view is exactly what Animator records. In the Python console, type:

```python
mtm_lock()
```

The 3D view moves into its own window, locked at **1280 × 720**. (This is the same as **Undock 3D Viewer** and **Viewer Size** in Animator's **Output Viewer Setup** panel.) Your Animator video will be this size. 1280 × 720 fits on any laptop screen; a bigger size, e.g. `mtm_lock(1600, 900)`, can be cut off on a small screen. `mtm_join` and your video editor scale it up to 1080p.

Then `mtm_setup()` again if the view moved, and `mtm_zoom(...)` until the body fills the window.

## Create the animation

1. Open the **Animator** module (**SlicerMorph** › **Utilities** › **Animator**, or search for `Animator`).
2. **Animation Parameters** › **Animation Node:** choose **Create new Animation**.
3. Click **Create Snapshot Timeline**. The snapshot editor opens next to the 3D view.
4. Set **Timeline span** to `14` seconds (`20` if you add the exploded view).
5. Check what Animator will fade: open **Advanced (camera / volume property)** in the editor. **Animated VolumeProperty** must be your rendering, named after its preset (e.g. **CT-Cardiac**). If it shows something else, see **The rendering doesn't fade** below.

!!! warning "Turn the volume rendering on first"

    Animator picks the volume rendering to animate when you click **Create Snapshot Timeline**. If the rendering is off at that moment, or your scene has more than one volume rendering, the skin-to-skeleton fade won't work. `mtm_setup()` and `mtm_lock()` make sure the rendering you see is the one Animator picks, so run one of them (again) right before you create the timeline.

## Capture the keyframes

For each row of the plan:

1. Set up the scene (turn the view, change the preset, change the opacity).
2. Click **Capture current state → new keyframe**.
3. In the keyframe's settings, type its **Label** and its **Time** (Animator guesses a time; change it to the one in the plan).

These are the keyframes from the plan:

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

In detail:

1. **Front (0 s):** capture the view from `mtm_setup()`.
2. **Left, Back, Right, Front again (2, 4, 6, 8 s):** before each one, type `mtm_turn(90)` in the console, then capture.
3. **Skeleton (10 s):** in **Volume Rendering**, change the **Preset** to **CT-AAA**. Capture. Animator blends the two presets, so the skin fades away between 8 and 10 s.
4. **Organs (12 s):** in **Segmentations**, set **Opacity** to `1`. In **Volume Rendering**, drag **Shift** all the way to the right, until the skeleton almost disappears. Capture.
5. **Hold (14 s):** capture again without changing anything.

Check your work: drag the **Time** slider in the editor. The 3D view shows the scene at that time.

!!! tip "Fix a keyframe"

    Select its thumbnail, set the scene up again, and click **Replace selected from current state**. To change a keyframe's time, type a new **Time**, or drag its thumbnail along the timeline. Right-click a thumbnail to delete it.

    **Replace** updates the camera, the volume rendering and the crop box, but **not** what's shown or hidden, or opacity. To fix those, delete the keyframe (**Delete selected**) and capture it again.

## Play the animation

Dragging the **Time** slider shows one moment at a time. To watch the whole animation like a video, play it with the **Sequence browser** toolbar. This plays it live in the 3D view; nothing is recorded yet (that's [Export](#export)).

The quick way, in the Python console:

```python
mtm_play()
```

It picks the right sequence in the toolbar, sets the speed to 60 frames per second, and plays the animation in a loop. `mtm_play(False)` stops it.

By hand:

1. Show the toolbar if you don't see it: **View** › **Toolbars** › **Sequence browser**.
2. In the toolbar's menu, choose the sequence for your animation. It's named after the animation, ending in `-Browser` (e.g. **Animation-Browser**). If there are several with the same name, choose the **last** one in the list (see the note below).
3. Set the speed (the number next to the play buttons) to `60` fps.
4. Click the **loop** button to play it over and over, then click **Play**.

!!! note "Why 60 fps?"

    Animator divides your animation into 60 frames per second: a 14-second animation is 840 frames, the same as the exported video. The toolbar starts at 10 fps, which plays your animation 6 times slower than the video. At 60 fps it plays at real speed. If your computer can't draw 60 frames per second, it skips frames to keep up.

!!! question "What are all these sequences in the menu?"

    Animator plays your animation by stepping through an empty "timing" sequence, one step per frame. When you create an animation, and again each time you change the **Timeline span**, it makes a **new** sequence browser, named after your animation, e.g. **Animation-Browser**, with a timing sequence named **Animation-TimingSequence**. The old ones stay in the scene, with the same name, and no longer do anything. A second animation gets **Animation_1-Browser**, and so on.

    - Only the newest one plays your animation: the last one in the menu. `mtm_play()` picks it for you, and renames the old ones **unused Animation-Browser**.
    - They're saved with your scene (`.mrb`), not as separate files. They hold no images: your keyframes are saved in the animation itself, and the video only exists once you export it.
    - Don't delete the one your animation uses. The unused ones are harmless.

## Add the exploded view (optional)

In an exploded view, every structure moves straight out from the center of the body, so you can see each one on its own, and then moves back. Animator can explode **models**, but not segmentations. So you need models of your segments, made in [Prepare the Scene](AnimationScene.md#make-models-for-the-exploded-view-optional), in a folder named **Everything** and hidden.

!!! warning "Make the models before you capture any keyframes"

    Each keyframe remembers what is shown and hidden. A keyframe captured before the models existed doesn't know about them, so they won't hide and show at the right times. If you made the models later, start a new animation (**Create new Animation**).

!!! warning "Make the timeline longer first"

    The exploded view adds 6 seconds. In the snapshot editor, change **Timeline span** from `14` to `20` seconds, so the timeline has room for the new keyframes.

Instead of **Hold (14 s)**, carry on with these keyframes:

| Time | Label | What you set before you capture it | **After this** |
|---|---|---|---|
| 14 s | Swap | Hide the segmentation, show the **Everything** folder. It looks exactly the same | **Explode models to next**, folder **Everything**, magnitude **10x** |
| 16 s | Exploded | Nothing | **Hold until next** |
| 17 s | Implode | Nothing | **Implode models to next**, folder **Everything**, magnitude **10x** |
| 19 s | Together | Nothing | (leave as is) |
| 20 s | Hold | Nothing | (leave as is) |

In detail:

1. **Swap (14 s):**
    1. Already captured **Hold (14 s)**? Select its thumbnail and click **Delete selected**. Don't use **Replace selected from current state**: it doesn't record what's shown or hidden, so the swap wouldn't happen.
    2. In **Data**, click the eye next to your segmentation to hide it, and the eye next to the **Everything** folder to show the models. Nothing changes in the 3D view: the models look exactly like the segmentation.
    3. Click **Capture current state → new keyframe**, and type the **Label** (`Swap`) and **Time** (`14`).
2. In the same keyframe's settings, set **After this** to **Explode models to next**. Two more settings appear: set **Models folder** to **Everything** and **Explode magnitude** to `10`. The models fly apart between 14 and 16 s.
3. **Exploded (16 s):** capture. Set **After this** to **Hold until next**, so the pieces stay apart for a second.
4. **Implode (17 s):** capture. Set **After this** to **Implode models to next**, **Models folder** to **Everything**, and **Explode magnitude** to `10` again. The pieces fly back between 17 and 19 s.
5. **Together (19 s)** and **Hold (20 s):** capture each without changing anything.

Drag the **Time** slider from 14 to 20 s to check it. At 10x, most pieces fly out of the view: that's the drama. For a calmer explosion, try `1` or `2` on both the explode and the implode keyframes.

!!! question "The models explode, but never come back"

    Check the **Implode** keyframe:

    - Its **Models folder** must be set. A new keyframe starts with no folder, and an implode with no folder does nothing.
    - It can't be the last keyframe. **Implode models to next** moves the models between this keyframe and the **next** one, so you need the **Together** keyframe after it.
    - Its **Explode magnitude** must match the explode keyframe's. If it's different, the models jump at the start of the implode.

## Export

1. Open the **Export** panel at the bottom of the Animator module.
2. **Video format:** **H.264 (high-quality)**.
3. **Output file:** click **Select a file...**, go to **Documents › MtM Animations** (or your own folder, if you used `mtm_folder`), and type a name, e.g. `animator`. **Animation size** shows the video's size: 1280 × 720 after `mtm_lock()`.
4. Click **Export**. Animator records 60 frames per second, so a 14-second animation is 840 frames (1200 with the exploded view): give it a minute or two.

Save the scene afterwards (`.mrb`): the animation and its keyframes are saved with it.

When you're done, `mtm_unlock()` puts the 3D view back in the main window.

!!! question "The rendering doesn't fade: the whole animation shows the skeleton"

    Animator is animating a different volume rendering (a hidden one, e.g. from a cropped copy of your scan), so the one you see just keeps its last preset. Your keyframes stored the wrong renderings, so start the timeline again:

    1. Close the snapshot editor.
    2. In **Volume Rendering**, set the preset back to **CT-Cardiac**, and type `mtm_setup()` (it makes sure Animator picks the rendering you see).
    3. In Animator, **Animation Node** › **Create new Animation**, then **Create Snapshot Timeline**, check **Animated VolumeProperty** (step 5 above), and capture the keyframes again. `mtm_turn(90)` makes this quick.

!!! note "Export says ffmpeg is missing"

    Run `mtm_setup()` once in this Slicer session: it finds ffmpeg and tells Slicer where it is. On a Mac, ffmpeg must be installed first (see [Setup](AnimationSetup.md)).

Next: add standard clips with the script ([Quick Clips](AnimationClips.md)), or go straight to [Edit and Upload](AnimationEdit.md). All the script's commands: [Command Reference](AnimationCommands.md).

More: the [Animator documentation](https://github.com/SlicerMorph/SlicerMorph/tree/master/Docs/Animator) and [tutorial](https://github.com/SlicerMorph/Tutorials/tree/main/Animator).
