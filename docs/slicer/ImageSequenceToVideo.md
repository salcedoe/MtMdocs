# Frames: How a Video Is Made

A video is a flip-book: a series of still pictures, called **frames**, shown one after another fast enough that your eye sees motion. On this page you make the frames yourself with Slicer's **Screen Capture** module, look at them, and turn them into a video.

!!! note "This is not part of the animation workflow"

    For your project, use [Animate with Keyframes](AnimationAnimator.md) and [Quick Clips](AnimationClips.md). They make the frames for you, out of sight. This page shows what happens behind the scenes, and how to make a video on a Mac without ffmpeg.

## Make the frames

Start with a volume rendering in the 3D view (see [Prepare the Scene](AnimationScene.md)).

1. Open the **Screen Capture** module.
2. **Main view:** your 3D view (**View1**). Leave **Capture all views** unchecked.

    !!! warning "Slicer 5.13 preview on a Mac: don't use Capture all views"

        In Slicer 5.13 preview version on a Mac screen (Retina), **Capture all views** puts the views on top of each other, so you get pictures inside pictures. Capture only the 3D view, or use Slicer 5.12, where it works.

3. **Capture mode:** **3D rotation**.
4. **Rotation range:** `-180` to `177`. That's 3° per frame for 120 frames, so the last frame stops one step before the first, and the turn loops smoothly.
5. **Output type:** **image series**.
6. **Number of images:** `120`.
7. **Output directory:** a new, empty folder, e.g. `Frames` on your Desktop. Use a new folder each time: Slicer overwrites files with the same names, but leaves extra old frames in place.
8. Click **Capture**. Slicer turns the view one step at a time and saves a picture after each step.

## Look at the frames

Open the folder. It has 120 picture files: `image_00000.png`, `image_00001.png`, and so on. Each file is one frame, the size of the 3D view on your screen (on a Mac screen, twice that number of pixels).

- **Mac:** select all the files (**⌘A**), press **Space**, and press the arrow keys to flip through them.
- **Windows:** open the first file in **Photos**, and press the right arrow key to flip through them.

Flip fast and the body turns. That's all a video is.

!!! tip "All the frames in one picture"

    Set **Number of images** to `12`, **Output type** to **lightbox image**, and click **Capture**. Screen Capture puts the 12 frames side by side in one picture (6 columns; change it under **Advanced** › **Lightbox image columns**), 30° apart. One picture that shows what frames are.

## Frame rate: the same frames, different videos

The **frame rate** is how many frames are shown each second (**fps**, frames per second). The frames don't change, only how long each one stays on screen:

| Frames | Frame rate | Video length |
|---|---|---|
| 120 | 15 fps | 8 seconds |
| 120 | 30 fps | 4 seconds |
| 120 | 60 fps | 2 seconds |

**Video length = number of frames ÷ frame rate.** Try it in Screen Capture: set **Output type** to **video**, and change **Video length** or **Video frame rate**. The other one changes with it, because the number of images is fixed.

Below about 12 fps the motion looks jerky. Movies use 24 fps, and most online video 30 or 60 fps.

## Turn the frames into a video (Mac, no ffmpeg)

Screen Capture's **video** output needs ffmpeg (see [Setup](AnimationSetup.md)). Without it, QuickTime Player can join an image series into a video:

![QuickTime Player](images/quicktime-player-logo.jpg){ width="50"}

1. Open **QuickTime Player**, and choose **File** › **Open Image Sequence…**.
2. Select your folder of frames.
3. Use these settings:
    - **Resolution:** `Actual size`
    - **Frame Rate:** `30 Frames Per Second`
    - **Encode For:** `Greater Compatibility`

    ![QuickTime image sequence settings](images/quicktime-popup-menu.jpg){ width="450"}

4. The frames play as a video. Save it with **File** › **Export As…** › **1080p**.

Try it twice, at 15 and 60 fps, and compare the two videos.

## Frames in the animation workflow

The tools in the workflow make frames the same way, in a temporary folder, and join them into a video for you:

| Tool | Frames |
|---|---|
| Animator | 60 frames per second: a 14-second animation is 840 frames |
| `mtm_rotate("body")` | 30 frames per second for 8 seconds: 240 frames |
| `mtm_join([...])` | Reads the frames of each clip, blends them at the cross-fades, and writes one video |

## What Screen Capture can do that Animator can't

| Screen Capture | Good for |
|---|---|
| **image series** output: keeps every frame as a file | Picking the perfect still for a slide or poster |
| **lightbox image**: frames side by side in one picture | Figures that show a turn or a sweep at a glance |
| **slice sweep** and **slice fade** in the 2D slice views | Scrolling through the slices of a scan |
| **sequence**: steps through time-series data | 4D data, e.g. a beating heart (cardiac cine CT) |
| **Capture all views**: the whole layout at once | 3D and slice views side by side in one video |
| **single frame**, with **Transparent background** or a **Watermark** (under **Advanced**) | Clean, high-resolution screenshots |

Animator is better for everything that changes over time: camera paths, fading presets and opacity, the exploded view. Screen Capture's 3D rotation is one fixed spin.
