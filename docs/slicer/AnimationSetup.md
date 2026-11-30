# Animations: Setup

In this section, you make a short movie of a 3D rendering: the body turns, the skin fades away to the skeleton, and your segmentation appears. You build it in three steps:

1. **Prepare the scene** with the MtM animation script: a 3D-only view, black background, front view ([Prepare the Scene](AnimationScene.md)).
2. **Animate** with keyframes in the **Animator** module ([Animate with Keyframes](AnimationAnimator.md)), or make standard clips with the script ([Quick Clips](AnimationClips.md)).
3. **Edit and upload**: add a title and music, export at 1080p, and upload to YouTube ([Edit and Upload](AnimationEdit.md)).

Do the setup below once per computer.

!!! note "Which Slicer?"

    Use **Slicer 5.13** on a Mac and **Slicer 5.12** on Windows. Install the extension and ffmpeg in the Slicer you use for the animation.

## Install ffmpeg

Slicer uses a free program, **ffmpeg**, to turn the images it captures into a video.

=== "Windows"

    Nothing to do now. The first time you make a video, Slicer offers to download ffmpeg. Click **OK**.

=== "Mac"

    On a Mac, you first install another free program, **Homebrew**, and then use Homebrew to install **ffmpeg**. You type all the commands below in the Mac **Terminal** app (Applications › Utilities).

    **1. Check whether you already have Homebrew**

    Open **Terminal**, type `brew --version`, and press Return.

    - It shows a version number (e.g. `Homebrew 4.6.3`): you have Homebrew. Skip to **3. Install ffmpeg**.
    - It shows `command not found: brew`: install Homebrew first (step 2).

    **2. Install Homebrew**

    1. Go to [brew.sh](https://brew.sh) and click the copy icon next to the install command (right under the big heading "Install Homebrew").
    2. Paste the command at the prompt in the Terminal, and press Return.
    3. When it asks for your **password**, type your Mac login password and press Return. Nothing appears on screen while you type it: that's normal.
    4. When it says **Press RETURN/ENTER to continue**, press Return.
    5. Wait. Homebrew may also download Apple's Command Line Tools, which can take 5–15 minutes. Don't close the Terminal.
    6. At the end, Homebrew prints **Next steps** with two or three commands. Copy each one, paste it into the Terminal, and press Return. If you skip this, the Terminal says `command not found: brew` later.

    !!! warning "Your Mac account must be an administrator"

        Homebrew installs only from an administrator account. On some school- or work-managed Macs you can't install it: ask your IT department, or make your videos on another computer.

    **3. Install ffmpeg**

    Copy the following, paste it into the Terminal, and press Return:

    ```bash
    brew update && brew install ffmpeg
    ```

    This updates Homebrew and installs ffmpeg (or updates it, if you already have it). ffmpeg comes with many supporting programs, so this can take 5–15 minutes.

    **4. Check where ffmpeg is installed**

    ```bash
    which ffmpeg
    ```

    It should print `/opt/homebrew/bin/ffmpeg` (or `/usr/local/bin/ffmpeg` on older Intel Macs).

    If it prints nothing, close the Terminal, open a new Terminal window, and try again. If it still prints nothing, run `brew install ffmpeg` again and read any error it prints.

    The MtM animation script finds ffmpeg there and tells Slicer, so you don't need to type the path into the Screen Capture module.

    !!! tip "Use the short path"

        If you ever set the path by hand (**Screen Capture** › **Advanced** › **ffmpeg executable**), use `/opt/homebrew/bin/ffmpeg`. A path with a version number in it, like `/opt/homebrew/Cellar/ffmpeg/8.0_2/bin/ffmpeg`, stops working the next time Homebrew updates ffmpeg.

## Install SlicerMorph

The **Animator** module comes with the **SlicerMorph** extension.

1. Open the **Extensions Manager** (the blue puzzle-piece button in the toolbar, or **View** › **Extensions Manager**).
2. Click **Install Extensions**, search for `SlicerMorph`, and click **Install**. Slicer also installs the extensions SlicerMorph needs.
3. Click **Restart** at the bottom right when it's done.
4. Check: the module menu now has **SlicerMorph** › **Utilities** › **Animator** (or search for `Animator` with the magnifying glass next to the module menu).

## Load the MtM animation script

The script adds a few commands to Slicer's Python console. You load it each time you start Slicer.

1. Open the Python console: **View** › **Python Console**.
2. Copy this line (copy icon at the right of the box), click in the console, paste, and press Return:

    ```python
    import urllib.request; exec(urllib.request.urlopen("https://salcedoe.github.io/MtMdocs/slicer/scripts/mtm_animation.py").read())
    ```

The console prints a short summary of the commands.

??? example "Read the script, or load it without the internet"

    [Download mtm_animation.py](scripts/mtm_animation.py). To load your copy, type this in the console, with the path to your file between the quotes:

    ```python
    exec(open(r"C:\Users\you\Downloads\mtm_animation.py").read())
    ```

    ```python
    --8<-- "docs/slicer/scripts/mtm_animation.py"
    ```

| Command | What it does |
|---|---|
| `mtm_setup()` | 3D view only, black background, no box or labels, front view, zoomed in a little. Also finds ffmpeg. |
| `mtm_zoom(1.2)` | Zooms in (use `0.8` to zoom out), and remembers the view |
| `mtm_save_view()` | Remembers the current view, after you move it by hand |
| `mtm_play()` | Plays your Animator animation in the 3D view, like a video (`mtm_play(False)` stops) |
| `mtm_rotate("body")` | One full turn, saved as `body.mp4` |
| `mtm_sweep("slices")` | An axial slice moves from head to feet through the 3D view, saved as `slices.mp4` |
| `mtm_join(["body", "skeleton"])` | Joins clips in order with cross-fades, saved as `movie.mp4` |
| `mtm_systems()` | Lists the body systems (bones, organs, ...) in your segmentation, e.g. from TotalSegmentator |
| `mtm_show("bones")` | Shows only the segments of one or more systems |
| `mtm_models("Organs", "organs")` | Makes models of segments, in a folder in the **Data** module |
| `mtm_explode("explode", "Organs")` | The models in a folder fly apart and back, saved as `explode.mp4` |

Every video is **1920 × 1080** (1080p) at 30 frames per second, and goes to **Documents › MtM Animations**.
