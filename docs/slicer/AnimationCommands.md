# Animations: Command Reference

Every command in the MtM animation script, on one page. Load the script first ([Setup](AnimationSetup.md#load-the-mtm-animation-script)):

```python
import urllib.request; exec(urllib.request.urlopen("https://salcedoe.github.io/MtMdocs/slicer/scripts/mtm_animation.py").read())
```

Type each command in Slicer's Python console (**View** › **Python Console**). Text in quotes is a name you choose; `name=value` options are optional, and you can leave out any you don't need.

## Where videos are saved

| Command | What it does |
|---|---|
| `mtm_folder("~/Desktop/My clips")` | Saves the script's videos in another folder from now on (`~` is your home folder). The default is **Documents › MtM Animations** |

!!! note "Set the folder each time you load the script"

    Loading the script resets everything, including the folder. If you use your own folder, type `mtm_folder(...)` again after you load the script. `mtm_join` also looks for clips in this folder.

## Set up the view

| Command | What it does |
|---|---|
| `mtm_setup()` | 3D view only, black background, no box, labels or orientation marker, front view, zoomed in a little. Also finds ffmpeg |
| `mtm_setup("left")` | The same, looking from the left. Also `"right"`, `"posterior"`, `"superior"`, `"inferior"` |
| `mtm_setup(zoom=1)` | The same, without zooming in (the default is `1.5`) |
| `mtm_zoom(1.2)` | Zooms in; `mtm_zoom(0.8)` zooms out. Remembers the new view |
| `mtm_save_view()` | Remembers the current view, after you move it with the mouse |
| `mtm_restore_view()` | Goes back to the remembered view |

## Animator helpers

| Command | What it does |
|---|---|
| `mtm_lock()` | Moves the 3D view into its own window, locked at 1280 × 720, the size of your Animator video |
| `mtm_lock(1600, 900)` | The same, at another size. Keep it 16:9, and small enough to fit on your screen |
| `mtm_unlock()` | Puts the 3D view back in the main window |
| `mtm_turn(90)` | Turns the view 90° around the body's long axis, for the next keyframe. `mtm_turn(-90)` turns the other way |
| `mtm_turn(90, axis="pitch")` | Turns the view 90° head over heels |
| `mtm_play()` | Plays your Animator animation in the 3D view, like a video, at 60 fps, in a loop |
| `mtm_play(False)` | Stops it |

## Quick clips

Each clip starts from the remembered view, and is saved as a video named after the first word in quotes.

| Command | What it does |
|---|---|
| `mtm_rotate("body")` | One full turn in 8 seconds, saved as `body.mp4` |
| `mtm_rotate("body", seconds=12)` | A slower turn |
| `mtm_rotate("body", degrees=180)` | Half a turn |
| `mtm_rotate("tumble", axis="pitch")` | Head over heels instead of around the long axis |
| `mtm_sweep("slices")` | An axial slice moves from head to feet in 4 seconds, with the rendering cut away above it, saved as `slices.mp4` |
| `mtm_sweep("slices", seconds=6)` | A slower sweep |
| `mtm_sweep("slices", cut=False)` | Don't cut the rendering away |
| `mtm_sweep("slices", tilt=0)` | Look straight at the front (the default tips the view down 20°) |
| `mtm_sweep("slices", air=1)` | For MRI: makes the black background on the slice see-through (the default, `-300`, suits CT) |
| `mtm_explode("explode", "Organs")` | The models in the **Organs** folder fly apart, hold, and come back, in 6 seconds, saved as `explode.mp4` |
| `mtm_explode("explode", "Everything", magnitude=10)` | Fly much farther (the default is `2`) |
| `mtm_explode("explode", "Organs", seconds=10, hold=3)` | Slower, and holds the exploded view for 3 seconds |

## Join clips

| Command | What it does |
|---|---|
| `mtm_join(["body", "skeleton", "slices"])` | Joins the clips in that order with 1-second cross-fades, saved as `movie.mp4` |
| `mtm_join(["body", "skeleton"], fade=2)` | 2-second cross-fades (`fade=0.5` for half a second) |
| `mtm_join(["body", "skeleton"], name="final")` | Saves the result as `final.mp4` |
| `mtm_join(["/Users/you/Desktop/animator.mp4", "body"])` | Uses a video from another folder, by its full path (on Windows: `r"C:\Users\you\Desktop\animator.mp4"`) |

## Segmentations and models

These work best with TotalSegmentator, and with any segmentation whose segments have anatomical names. Systems: `bones`, `muscles`, `cardiovascular`, `respiratory`, `digestive`, `urinary`, `endocrine`, `nervous`, `other`; groups: `organs` (everything except bones and muscles) and `all`.

| Command | What it does |
|---|---|
| `mtm_systems()` | Lists the systems in your segmentation, and the segments in each |
| `mtm_show("bones")` | Shows only the bones in the segmentation, and hides the rest |
| `mtm_show("cardiovascular", "respiratory")` | Shows only those two systems |
| `mtm_show("all")` | Shows every segment again |
| `mtm_models("Everything")` | Makes a model of every visible segment, in a folder named **Everything** (Data module), and hides the segmentation |
| `mtm_models("Organs", "organs")` | Makes models of one or more systems, in a folder named **Organs** |

With more than one segmentation, these use the one shown in 3D with the most segments. To choose, add its name: `mtm_models("Everything", segmentation="CTACardio Crop segmentation")`.

## Video sizes and frame rates

| Video | Size | Frame rate |
|---|---|---|
| Script clips: `mtm_rotate`, `mtm_sweep`, `mtm_explode`, `mtm_join` | 1920 × 1080 (1080p) | 30 fps |
| Animator export | The locked view size: 1280 × 720 with `mtm_lock()` | 60 fps |
| Your final movie (iMovie or Clipchamp) | 1920 × 1080 (1080p) | set by the editor |

The script captures the 3D view at its size on your screen, and scales it to 1920 × 1080: a bigger view gives a sharper clip. `mtm_join` and your video editor scale the Animator video up to 1080p, so the sizes don't need to match.
