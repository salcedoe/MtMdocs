# Animations: Prepare the Scene

Every clip in your movie should start from the **same view, at the same size**, so the clips line up and the cross-fades look smooth. Here you set that up once. The example uses the **CTACardio** sample dataset; use your own scan and segmentation the same way.

!!! note "Before you start"

    Do the [Setup](AnimationSetup.md) first: ffmpeg, SlicerMorph, and the MtM animation script loaded in the Python console.

## Load the data

1. Load your scan and your segmentation (**File** › **Add Data**), or your saved scene (`.mrb`).
2. Show the segmentation in 3D: in the **Segment Editor**, click **Show 3D**. For an animation, show only the structures you want in the movie (eye icons in the **Segmentations** module).

## Render the body

1. Open the **Volume Rendering** module.
2. **Volume:** choose your scan, and click the eye icon to show it.
3. **Preset:** choose **CT-Cardiac** (skin, muscle and contrast-filled vessels). Move the **Shift** slider until the skin looks solid.
4. **Crop the table** out of the scene: check **Enable** next to **Crop**, click **Display ROI**, drag the ROI's handles in the 3D view until the table is outside the box, then click **Display ROI** again to hide the box.

## Set up the view

In the Python console, type:

```python
mtm_setup()
```

The layout switches to a single 3D view with a black background, the box, labels and orientation marker are hidden, the slice planes are hidden in 3D, and the camera looks at the **front** of the body. The console also prints where ffmpeg is.

Now adjust the view:

- Too small or too big? `mtm_zoom(1.2)` zooms in, `mtm_zoom(0.8)` zooms out.
- Moved the view with the mouse? Type `mtm_save_view()` to remember it.
- Want the starting view back? `mtm_restore_view()`.

!!! tip "Make the 3D view big"

    Slicer captures the 3D view at its size on your screen, and the script scales it to 1920 × 1080. A bigger view gives a sharper movie, so maximize the Slicer window before you capture. Animator can also lock the view at exactly 1920 × 1080 (see [Animate with Keyframes](AnimationAnimator.md)).

## Save the scene

Save now (**File** › **Save Data**, or as a `.mrb` file), so you can come back to exactly this setup.
