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

## Make models for the exploded view (optional)

Skip this unless you want the exploded view in [Animate with Keyframes](AnimationAnimator.md#add-the-exploded-view-optional), or the `mtm_explode` clip in [Quick Clips](AnimationClips.md#exploded-view). Animator and `mtm_explode` move **models**, and can't move a segmentation, so you make a model of each segment first.

!!! warning "Models look exactly like your segmentation"

    A model is a **copy** of a segment's 3D surface. In the 3D view you can't tell the two apart, so:

    - Show either the segmentation **or** its models, never both. `mtm_models` hides the segmentation for you.
    - Editing the segmentation doesn't change the models. If you fix a segment, make the models again.
    - Models are listed in the **Data** module, in their own folder, not in **Segmentations** or the **Segment Editor**.

### Make the models in the Data module

1. Open the **Data** module, and click the arrow next to your segmentation (e.g. **CTACardio Crop segmentation**) to see its segments.
2. Show (eye icon) only the segments you want as models, and hide the rest. For the Animator exercise, show them all.
3. **Right-click one of the segments inside the segmentation** (e.g. **heart**), and choose **Export visible segments to models**.

    !!! warning "Right-click a segment, not the segmentation"

        Right-click a segment in the list under your segmentation. Right-clicking the segmentation node's own row (the one with the sagittal brain cross-sections) shows a different menu, without this option.

4. A new folder appears, named after your segmentation and ending in `-models` (e.g. **CTACardio Crop segmentation-models**). It has one model per visible segment, each named after its segment. Double-click the folder's name and rename it **Everything**.
5. Click the eye next to your segmentation to hide it. The 3D view doesn't change: you now see the models. Click the eye on and off to compare the two.

If you have more than one segmentation, the models come from the one whose segment you right-clicked.

For the Animator exercise, the animation starts with the segmentation, so swap back for now:

1. Click the eye next to the **Everything** folder to hide the models.
2. Click the eye next to your segmentation to show it again.

### The same with the script

The script does steps 3 to 5 in one line:

```python
mtm_models("Everything")
```

It makes a model of every segment you can see, in a folder named **Everything**, and hides the segmentation. Running it again replaces the models in that folder. Then swap back as above for the Animator exercise.

**Which segmentation does it use?** The one shown in 3D. If more than one is shown, it uses the one with the most segments, and the console says which one it picked. To choose, add the segmentation's name as the **Data** module shows it:

```python
mtm_models("Everything", segmentation="CTACardio Crop segmentation")
```

`mtm_systems` and `mtm_show` (below) choose the segmentation the same way, and take `segmentation="..."` too.

### Choose structures by body system

A TotalSegmentator segmentation has dozens of segments, so picking a few by clicking eye icons takes a long time. The script sorts segments into body systems by name. It's made for TotalSegmentator, but works with any segmentation whose segments have anatomical names (see **Which segments go where?** below):

```python
mtm_systems()
```

lists every system in your segmentation, and the segments in each one. The systems are `bones`, `muscles`, `cardiovascular`, `respiratory`, `digestive`, `urinary`, `endocrine`, `nervous` and `other`. Two groups combine them: `organs` (everything except bones and muscles) and `all`.

| Example | What it does |
|---|---|
| `mtm_show("bones")` | Shows only the bones in the segmentation, and hides the rest |
| `mtm_show("cardiovascular", "respiratory")` | Shows only the heart, vessels, lungs and trachea |
| `mtm_show("all")` | Shows every segment again |
| `mtm_models("Bones", "bones")` | Makes models of the bones only, in a folder named **Bones** |
| `mtm_models("Organs", "organs")` | Makes models of everything except bones and muscles, in a folder named **Organs** |

!!! tip "Explode only the organs"

    Make two folders of models, **Bones** and **Organs**:

    ```python
    mtm_models("Bones", "bones")
    mtm_models("Organs", "organs")
    ```

    Then explode only **Organs** (choose it as the **Models folder** in Animator, or `mtm_explode("explode", "Organs")`). The organs burst out of a rib cage that stays in place.

!!! note "Which segments go where?"

    The script sorts segments by words in their names, e.g. "rib" or "vertebra" (bones), "artery" or "heart" (cardiovascular), "lung" (respiratory). So it works with your own segmentation too, if you named your segments after the anatomy: a segment named **Left kidney** goes in `urinary`, but **Segment_1** goes in `other`. Check the list from `mtm_systems()` before you rely on it.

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

    Slicer captures the 3D view at its size on your screen, and the script scales it to 1920 × 1080. A bigger view gives a sharper movie, so maximize the Slicer window before you capture. For Animator, `mtm_lock()` locks the view at 1280 × 720 instead (see [Animate with Keyframes](AnimationAnimator.md#lock-the-view-size)).

## Save the scene

Save now (**File** › **Save Data**, or as a `.mrb` file), so you can come back to exactly this setup.
