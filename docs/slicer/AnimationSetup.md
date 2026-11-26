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

    You install ffmpeg with **Homebrew**, a free installer for command-line programs.

    1. Open the **Terminal** app (Applications › Utilities).
    2. Already have Homebrew? Type `brew --version` and press Return. If it prints a version number, skip to step 4.
    3. Go to [brew.sh](https://brew.sh), click the copy icon next to the install command, paste it into the Terminal, and press Return. Follow the instructions it prints at the end (it may ask you to paste two more lines).
    4. Type this, and press Return:

        ```bash
        brew install ffmpeg
        ```

    5. Check where it went:

        ```bash
        which ffmpeg
        ```

        It should print `/opt/homebrew/bin/ffmpeg` (or `/usr/local/bin/ffmpeg` on older Intel Macs).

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
| `mtm_rotate("body")` | One full turn, saved as `body.mp4` |
| `mtm_sweep("slices")` | An axial slice moves from head to feet through the 3D view, saved as `slices.mp4` |
| `mtm_join(["body", "skeleton"])` | Joins clips in order with cross-fades, saved as `movie.mp4` |

Every video is **1920 × 1080** (1080p) at 30 frames per second, and goes to **Documents › MtM Animations**.
