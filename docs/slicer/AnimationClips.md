# Animations: Quick Clips

The MtM animation script makes the standard clips with one command each, and joins them into one movie with cross-fades. Use it on its own for a quick movie, or to add clips before or after your [Animator](AnimationAnimator.md) animation.

!!! note "Before you start"

    Do the [Setup](AnimationSetup.md) and [Prepare the Scene](AnimationScene.md) first: the script is loaded, `mtm_setup()` has run, and the view is where you want every clip to start.

Every clip starts from the **saved view** (`mtm_save_view()`) and goes back to it when it's done, so all clips line up. Clips are 1920 × 1080, 30 frames per second, saved in **Documents › MtM Animations**. To save them somewhere else, type `mtm_folder("~/Desktop/My clips")` (with your folder) after you load the script. All commands: [Command Reference](AnimationCommands.md).

## Rotations

```python
mtm_rotate("body")
```

One full turn around the body's long axis, starting and ending at the front, in 8 seconds. Then change the scene and make the next clip from the same start. For example, the skeleton: in **Volume Rendering**, change the **Preset** to **CT-AAA**, then:

```python
mtm_rotate("skeleton")
```

![Body and skeleton rotation clips](images/anim-rotate-clips.jpg)

Options:

| Example | What it does |
|---|---|
| `mtm_rotate("body", seconds=12)` | Slower turn (8 s is the default) |
| `mtm_rotate("body", degrees=180)` | Half a turn, front to back |
| `mtm_rotate("tumble", axis="pitch")` | Head over heels instead of around the long axis |

Make your segmentation the star: hide the volume rendering (eye icon in **Volume Rendering**), show your segments in 3D, and `mtm_rotate("organs")`.

## Slice sweep

```python
mtm_sweep("slices")
```

An axial slice moves from head to feet in 4 seconds. The volume rendering above the slice is cut away, so you see the cut surface, and the view is tipped down a little so you look onto the slice.

![Slice sweep with the rendering cut away above the slice](images/anim-sweep-cut.jpg)

| Example | What it does |
|---|---|
| `mtm_sweep("slices", seconds=6)` | Slower sweep |
| `mtm_sweep("slices", cut=False)` | Don't cut the rendering away |
| `mtm_sweep("slices", tilt=0)` | Look straight at the front |
| `mtm_sweep("slices", air=1)` | For MRI: makes the black background see-through (the default, -300, suits CT) |

## Exploded view

```python
mtm_explode("explode", "Organs")
```

The models in the **Organs** folder fly straight out from the center of the body, hold for a second, and fly back, in 6 seconds. Anything else you show (e.g. the **Bones** models) stays in place. You need models first: see [Make models for the exploded view](AnimationScene.md#make-models-for-the-exploded-view-optional).

![Organs exploding out of the rib cage](images/anim-explode.jpg)

| Example | What it does |
|---|---|
| `mtm_explode("explode", "Everything", magnitude=10)` | Every structure flies far apart, most of them out of the view |
| `mtm_explode("explode", "Organs", magnitude=1)` | A gentler explosion (2 is the default) |
| `mtm_explode("explode", "Organs", seconds=10, hold=3)` | Slower, and holds the exploded view for 3 seconds |

`magnitude` sets how far the pieces fly: at 2, each piece ends up three times as far from the center as it started.

## Join the clips

`mtm_join` plays your clips one after the other, with a cross-fade between each pair, and saves the result as one new video.

```python
mtm_join(["body", "skeleton", "slices"])
```

- The list in square brackets is the clips, **in the order they play**. Each name is a video file in **Documents › MtM Animations**, without the `.mp4`: `"body"` means `body.mp4`.
- Each cross-fade lasts 1 second.
- The new video is saved as `movie.mp4`, in **MtM Animations**. Your clips stay as they are.

Clips of any size are scaled to 1920 × 1080, with black bars if the shape doesn't match.

### Add your Animator video

`mtm_join` works with any `.mp4` video, including the one you exported from [Animator](AnimationAnimator.md). How you name it depends on where you saved it:

- **Saved in MtM Animations** (as the Animator page suggests): use its file name, without `.mp4`. If you exported it as `animator.mp4`:

    ```python
    mtm_join(["animator", "slices"])
    ```

- **Saved somewhere else**: use its full path, between quotes, starting with `/` on a Mac or `C:\` on Windows. To get the path on a Mac, right-click the file in Finder, hold **Option**, and choose **Copy "animator.mp4" as Pathname**. On Windows, right-click the file and choose **Copy as path** (on Windows 10, Shift + right-click). It copies the path with the quotes already around it.

    ```python
    mtm_join(["/Users/you/Desktop/animator.mp4", "slices"])
    ```

    On Windows, type an `r` right before the opening quote, so the backslashes work:

    ```python
    mtm_join([r"C:\Users\you\Desktop\animator.mp4", "slices"])
    ```

### Options

Add options after the list, separated by commas:

| Example | What it does |
|---|---|
| `mtm_join(["body", "skeleton"], fade=2)` | 2-second cross-fades (slower, softer) |
| `mtm_join(["body", "skeleton"], fade=0.5)` | Half-second cross-fades (quicker) |
| `mtm_join(["body", "skeleton"], name="final")` | Saves the result as `final.mp4` instead of `movie.mp4` |
| `mtm_join(["animator", "body", "slices"], fade=2, name="final")` | Both: 2-second cross-fades, saved as `final.mp4` |

!!! warning "Use a new name to keep an older movie"

    `mtm_join` replaces `movie.mp4` (or whatever `name` you give) each time you run it. Use `name="..."` to keep more than one version.

!!! tip "Hold the last frame"

    A movie that stops on the last frame of a turn feels abrupt. In your video editor, add a 2-second freeze frame or title at the end ([Edit and Upload](AnimationEdit.md)).

## No ffmpeg on your Mac?

The script needs ffmpeg to make videos. Without it, use the **Screen Capture** module with **Output type** set to **image series**, then turn the images into a video with QuickTime ([Frames: how a video is made](ImageSequenceToVideo.md#turn-the-frames-into-a-video-mac-no-ffmpeg)).
