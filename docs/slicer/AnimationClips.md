# Animations: Quick Clips

The MtM animation script makes the standard clips with one command each, and joins them into one movie with cross-fades. Use it on its own for a quick movie, or to add clips before or after your [Animator](AnimationAnimator.md) animation.

!!! note "Before you start"

    Do the [Setup](AnimationSetup.md) and [Prepare the Scene](AnimationScene.md) first: the script is loaded, `mtm_setup()` has run, and the view is where you want every clip to start.

Every clip starts from the **saved view** (`mtm_save_view()`) and goes back to it when it's done, so all clips line up. Clips are 1920 × 1080, 30 frames per second, in **Documents › MtM Animations**.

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

## Join the clips

```python
mtm_join(["body", "skeleton", "slices"])
```

Joins the clips in that order, with a 1-second cross-fade between them, into `movie.mp4`. To include your Animator video, add its name (if it's in **MtM Animations**) or its full path:

```python
mtm_join(["animator", "slices"], name="final")
```

`fade=2` makes longer cross-fades, `fade=0.5` shorter ones. Clips of any size are scaled to 1920 × 1080, with black bars if the shape doesn't match.

!!! tip "Hold the last frame"

    A movie that stops on the last frame of a turn feels abrupt. In your video editor, add a 2-second freeze frame or title at the end ([Edit and Upload](AnimationEdit.md)).

## No ffmpeg on your Mac?

The script needs ffmpeg to make videos. Without it, use the **Screen Capture** module with **Output type** set to **image series**, then turn the images into a video with QuickTime ([Image sequence to video](ImageSequenceToVideo.md)).
