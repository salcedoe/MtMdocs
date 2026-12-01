"""MtM animation helpers for 3D Slicer (Muddling through Medical Imaging).

Load it in Slicer's Python console (View > Python Console), then type:

    mtm_setup()                         # 3D view only, black background, front view, finds ffmpeg
    mtm_lock()                          # 3D view in its own window, locked at 1280 x 720 (needs SlicerMorph)
    mtm_unlock()                        # put the 3D view back in the main window
    mtm_zoom(1.2)                       # zoom in a little more (0.8 zooms out)
    mtm_save_view()                     # remember the camera (after you move it by hand)
    mtm_restore_view()                  # go back to the remembered camera
    mtm_turn(90)                        # turn the view 90 degrees (for Animator keyframes)
    mtm_play()                          # play your Animator animation like a video (mtm_play(False) stops)
    mtm_rotate("body")                  # one full turn -> body.mp4
    mtm_sweep("slices")                 # axial slice sweeps through the 3D view -> slices.mp4
    mtm_join(["body", "skeleton"])      # join clips with cross-fades -> movie.mp4

Segmentations and models (e.g. TotalSegmentator):

    mtm_systems()                       # list the body systems in your segmentation
    mtm_show("bones")                   # show only the bones ("organs", "cardiovascular", "all", ...)
    mtm_models("Organs", "organs")      # make models of the organs, in a folder named Organs
    mtm_explode("explode", "Organs")    # the Organs models fly apart and back -> explode.mp4

    mtm_folder("~/Desktop/My clips")    # save videos in another folder (default: Documents/MtM Animations)

Script videos are 1920 x 1080 at 30 frames per second.
All commands and options: https://salcedoe.github.io/MtMdocs/slicer/AnimationCommands/
"""
import os
import re
import shutil
import subprocess
import tempfile

import ctk
import slicer

MTM = {
    "folder": os.path.join(os.path.expanduser("~"), "Documents", "MtM Animations"),
    "fps": 30,
    "width": 1920,
    "height": 1080,
    "camera": None,
}


# ---------- helpers ----------

def _capture_logic():
    import ScreenCapture
    return ScreenCapture.ScreenCaptureLogic()


def _ffmpeg():
    """Find ffmpeg: Screen Capture's setting, then the usual install places."""
    logic = _capture_logic()
    path = logic.getFfmpegPath()
    if path and os.path.isfile(path):
        return path
    for p in [shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg"]:
        if p and os.path.isfile(p):
            logic.setFfmpegPath(p)  # Screen Capture remembers it too
            return p
    if os.name == "nt" and logic.ffmpegDownload():  # Windows: Slicer downloads it
        return logic.getFfmpegPath()
    raise RuntimeError("ffmpeg not found. Mac: run 'brew install ffmpeg' in Terminal, then try again.")


def _view():
    widget = slicer.app.layoutManager().threeDWidget(0)
    return widget.threeDView(), widget.mrmlViewNode()


def _path(name):
    name = name if name.lower().endswith(".mp4") else name + ".mp4"
    return name if os.path.isabs(name) else os.path.join(MTM["folder"], name)


def _encode(frames_dir, name):
    """PNG frames -> 1920x1080 H.264 video. Black bars fill any leftover space."""
    os.makedirs(MTM["folder"], exist_ok=True)
    w, h = MTM["width"], MTM["height"]
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
          f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black,setsar=1,format=yuv420p")
    out = _path(name)
    cmd = [_ffmpeg(), "-nostdin", "-y", "-framerate", str(MTM["fps"]), "-i",
           os.path.join(frames_dir, "img_%05d.png"), "-vf", vf,
           "-c:v", "libx264", "-crf", "18", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    shutil.rmtree(frames_dir, ignore_errors=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg failed:\n" + r.stderr[-1500:])
    print(f"Saved {out}")
    return out


def _duration(path):
    r = subprocess.run([_ffmpeg(), "-nostdin", "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    if not m:
        raise RuntimeError(f"Can't read the length of {path}")
    hh, mm, ss = m.groups()
    return int(hh) * 3600 + int(mm) * 60 + float(ss)


# ---------- what students type ----------

def mtm_folder(folder):
    """Save videos in another folder."""
    MTM["folder"] = os.path.expanduser(folder)
    print(f"Videos go to {MTM['folder']}")


def mtm_setup(direction="anterior", zoom=1.5):
    """3D view only, black background, no box/labels/orientation marker, slices hidden, front view."""
    lm = slicer.app.layoutManager()
    lm.setLayout(slicer.vtkMRMLLayoutNode.SlicerLayoutOneUp3DView)
    view, node = _view()
    node.SetBackgroundColor(0, 0, 0)
    node.SetBackgroundColor2(0, 0, 0)
    node.SetBoxVisible(False)
    node.SetAxisLabelsVisible(False)
    node.SetOrientationMarkerType(slicer.vtkMRMLAbstractViewNode.OrientationMarkerTypeNone)
    for color in ["Red", "Yellow", "Green"]:
        slicer.mrmlScene.GetNodeByID(f"vtkMRMLSliceNode{color}").SetSliceVisible(False)
    axes = {"anterior": ctk.ctkAxesWidget.Anterior, "posterior": ctk.ctkAxesWidget.Posterior,
            "left": ctk.ctkAxesWidget.Left, "right": ctk.ctkAxesWidget.Right,
            "superior": ctk.ctkAxesWidget.Superior, "inferior": ctk.ctkAxesWidget.Inferior}
    view.resetFocalPoint()
    view.lookFromAxis(axes[direction.lower()])
    view.resetCamera()
    mtm_zoom(zoom)
    _name_visible_rendering()
    path = _ffmpeg()  # also tells Screen Capture and Animator where ffmpeg is
    print(f"ffmpeg: {path}")
    print("Ready. Zoom or move the view if you like, then type mtm_save_view().")


def mtm_lock(width=1280, height=720):
    """Move the 3D view into its own window, locked at width x height (16:9). Needs SlicerMorph.
    1280 x 720 fits on any laptop screen; videos are scaled up to 1920 x 1080."""
    slicer.util.selectModule("Animator")
    controller = slicer.modules.AnimatorWidget.viewerSizeController
    if not controller.isUndocked():
        controller.onUndockViewer()
    controller.pinSize(width, height)
    slicer.app.processEvents()
    _name_visible_rendering()
    print(f"3D view locked at {width} x {height}. Animator: Output Viewer Setup shows the size.")


def mtm_unlock():
    """Put the 3D view back in the main window."""
    slicer.modules.AnimatorWidget.viewerSizeController.onRedockViewer()


def mtm_zoom(factor):
    """Zoom in (factor > 1) or out (factor < 1), then remember the view."""
    view, node = _view()
    cam = slicer.modules.cameras.logic().GetViewActiveCameraNode(node)
    cam.GetCamera().Dolly(factor)
    cam.ResetClippingRange()
    view.forceRender()
    mtm_save_view()


def mtm_save_view():
    """Remember the current camera, so every clip starts from exactly here."""
    cam = slicer.modules.cameras.logic().GetViewActiveCameraNode(_view()[1])
    MTM["camera"] = (cam.GetPosition(), cam.GetFocalPoint(), cam.GetViewUp())
    print("View saved.")


def mtm_restore_view():
    """Go back to the saved camera."""
    if not MTM["camera"]:
        return
    cam = slicer.modules.cameras.logic().GetViewActiveCameraNode(_view()[1])
    pos, focal, up = MTM["camera"]
    cam.SetPosition(pos)
    cam.SetFocalPoint(focal)
    cam.SetViewUp(up)
    cam.ResetClippingRange()
    _view()[0].forceRender()


def mtm_turn(degrees=90, axis="yaw"):
    """Turn the 3D view by an exact angle (for Animator keyframes). yaw = around the body's long axis."""
    view = _view()[0]
    view.setPitchRollYawIncrement(abs(degrees))
    if axis == "yaw":
        view.yawDirection = view.YawLeft if degrees > 0 else view.YawRight
        view.yaw()
    else:
        view.pitchDirection = view.PitchUp if degrees > 0 else view.PitchDown
        view.pitch()


def mtm_rotate(name, seconds=8, degrees=360, axis="yaw"):
    """Turn the 3D view (yaw = around the body's long axis, pitch = head over heels) and save name.mp4."""
    import ScreenCapture
    mtm_restore_view()
    view, node = _view()
    frames = int(round(seconds * MTM["fps"]))
    step = degrees / frames  # the last frame stops one step short, so a full turn loops smoothly
    tmp = tempfile.mkdtemp(prefix="mtm_")
    _capture_logic().capture3dViewRotation(
        node, 0, degrees - step, frames,
        ScreenCapture.AXIS_YAW if axis == "yaw" else ScreenCapture.AXIS_PITCH,
        tmp, "img_%05d.png")
    mtm_restore_view()
    return _encode(tmp, name)


def _visible_volume_rendering():
    for vr in slicer.util.getNodesByClass("vtkMRMLVolumeRenderingDisplayNode"):
        if vr.GetVisibility():
            return vr
    return None


def _name_visible_rendering():
    """Animator animates the first volume rendering named "VolumeRendering", even if it's hidden.
    Rename so the one you see is that one."""
    vr = _visible_volume_rendering()
    if not vr:
        print("Note: no volume rendering is showing. Turn it on before you create the Animator timeline.")
        return
    for other in slicer.util.getNodesByClass("vtkMRMLVolumeRenderingDisplayNode"):
        if other is not vr and other.GetName().startswith("VolumeRendering"):
            other.SetName("Hidden " + other.GetName())
    vr.SetName("VolumeRendering")
    volume = vr.GetDisplayableNode()
    print(f"Animator will animate the volume rendering of {volume.GetName() if volume else 'your volume'}.")


def mtm_sweep(name, seconds=4, slice_view="Red", tilt=20, cut=True, air=-300):
    """Show one slice in the 3D view and sweep it from head to feet (Red = axial). Saves name.mp4.
    cut=True also cuts the volume rendering away above the slice, so you see the cut surface.
    air: values below this are see-through on the slice (-300 suits CT; use 1 for MRI)."""
    mtm_restore_view()
    view, node = _view()
    slice_node = slicer.mrmlScene.GetNodeByID(f"vtkMRMLSliceNode{slice_view}")
    slice_logic = slicer.app.applicationLogic().GetSliceLogic(slice_node)
    bounds = [0, -1, 0, -1, 0, -1]
    slice_logic.GetLowestVolumeSliceBounds(bounds)
    start, end = bounds[5], bounds[4]  # head to feet
    original = slice_logic.GetSliceOffset()
    vr = _visible_volume_rendering() if (cut and slice_view == "Red") else None
    if vr:
        roi = vr.GetROINode() or slicer.modules.volumerendering.logic().CreateROINode(vr)
        was_cropping = vr.GetCroppingEnabled()
        roi_shown = roi.GetDisplayNode().GetVisibility()
        center, radius = [0.0] * 3, [0.0] * 3
        roi.GetXYZ(center)
        roi.GetRadiusXYZ(radius)
        bottom = center[2] - radius[2]
        # Cut a little below the slice: a cut exactly on the slice flickers (the two surfaces fight)
        volume = vr.GetDisplayableNode()
        gap = 1.5 * max(volume.GetSpacing()) if volume else 2.0
        vr.SetCroppingEnabled(True)
        roi.GetDisplayNode().SetVisibility(False)
    if tilt:  # look down on the body a little, so you see the top of the slice
        view.setPitchRollYawIncrement(tilt)
        view.pitchDirection = view.PitchDown
        view.pitch()
    slice_node.SetSliceVisible(True)
    # Hide the air around the body on the slice, so its black square doesn't cover the rendering
    background = slicer.mrmlScene.GetNodeByID(
        slice_logic.GetSliceCompositeNode().GetBackgroundVolumeID() or "")
    vdisp = background.GetDisplayNode() if background else None
    if vdisp:
        old_threshold = (vdisp.GetApplyThreshold(), vdisp.GetLowerThreshold(), vdisp.GetUpperThreshold())
        vdisp.SetThreshold(air, vdisp.GetUpperThreshold() if old_threshold[0] else 1e6)
        vdisp.SetApplyThreshold(1)
    frames = int(round(seconds * MTM["fps"]))
    tmp = tempfile.mkdtemp(prefix="mtm_")
    logic = _capture_logic()
    try:
        for i in range(frames):
            offset = start + (end - start) * i / (frames - 1)
            slice_logic.SetSliceOffset(offset)
            if vr:
                top = min(offset - gap, center[2] + radius[2])
                roi.SetXYZ(center[0], center[1], (top + bottom) / 2)
                roi.SetRadiusXYZ(radius[0], radius[1], max((top - bottom) / 2, 0.5))
            logic.captureImageFromView(view, os.path.join(tmp, f"img_{i:05d}.png"))
    finally:
        slice_logic.SetSliceOffset(original)
        slice_node.SetSliceVisible(False)
        if vdisp:
            vdisp.SetApplyThreshold(old_threshold[0])
            vdisp.SetThreshold(old_threshold[1], old_threshold[2])
        if vr:
            roi.SetXYZ(center)
            roi.SetRadiusXYZ(radius)
            vr.SetCroppingEnabled(was_cropping)
            roi.GetDisplayNode().SetVisibility(roi_shown)
        mtm_restore_view()
    return _encode(tmp, name)


def mtm_join(names, fade=1.0, name="movie"):
    """Join clips in order with cross-fades. names: ["body", "skeleton", ...] (files in the videos folder)."""
    paths = [_path(n) for n in names]
    for p in paths:
        if not os.path.isfile(p):
            raise FileNotFoundError(p)
    w, h, fps = MTM["width"], MTM["height"], MTM["fps"]
    parts = [f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
             f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps={fps},format=yuv420p[v{i}]"
             for i in range(len(paths))]
    last, total = "v0", _duration(paths[0])
    for i in range(1, len(paths)):
        out = f"x{i}"
        parts.append(f"[{last}][v{i}]xfade=transition=fade:duration={fade}:offset={total - fade:.3f}[{out}]")
        last, total = out, total + _duration(paths[i]) - fade
    cmd = [_ffmpeg(), "-nostdin", "-y"]
    for p in paths:
        cmd += ["-i", p]
    cmd += ["-filter_complex", ";".join(parts), "-map", f"[{last}]",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", _path(name)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg failed:\n" + r.stderr[-1500:])
    print(f"Saved {_path(name)} ({total:.1f} s)")
    return _path(name)


# ---------- segmentations, models and the exploded view ----------

# Body systems, matched by words in the segment names. Works with the names TotalSegmentator
# gives in Slicer ("L1 vertebra", "left rib 3") and its raw names ("vertebrae_L1", "rib_left_3").
# Checked in this order, so "portal vein and splenic vein" is cardiovascular, not digestive.
SYSTEMS = {
    "cardiovascular": ["heart", "aorta", "artery", "arteries", "vein", "vena cava", "venous",
                       "atrial appendage", "brachiocephalic trunk"],
    "bones": ["vertebra", "rib", "sternum", "costal cartilage", "clavicle", "scapula", "humerus",
              "hip", "sacrum", "femur", "skull", "patella", "tibia", "fibula", "radius", "ulna",
              "carpal", "tarsal", "mandible"],
    "muscles": ["muscle", "iliopsoas", "gluteus", "autochthon"],
    "respiratory": ["lung", "trachea", "bronch"],
    "digestive": ["esophagus", "stomach", "bowel", "duodenum", "colon", "rectum", "liver",
                  "gallbladder", "pancreas"],
    "urinary": ["kidney", "bladder", "ureter"],
    "endocrine": ["thyroid", "adrenal"],
    "nervous": ["spinal cord", "brain"],
}
# "organs" = everything except bones and muscles; "all" = every segment.


def _system_of(segment_name):
    name = segment_name.lower().replace("_", " ")
    for system, words in SYSTEMS.items():
        if any(w in name for w in words):
            return system
    return "other"


def _segmentation(name=None):
    """The segmentation to use: the one named, else the visible one with the most segments."""
    if name:
        return slicer.util.getNode(name)
    nodes = slicer.util.getNodesByClass("vtkMRMLSegmentationNode")
    if not nodes:
        raise RuntimeError("There is no segmentation in the scene. Load one first.")
    shown = [n for n in nodes if n.GetDisplayNode() and n.GetDisplayNode().GetVisibility()]
    choice = max(shown or nodes, key=lambda n: n.GetSegmentation().GetNumberOfSegments())
    others = [n for n in (shown or nodes) if n is not choice]
    if others:
        print(f'Using the segmentation "{choice.GetName()}". To use another one, add '
              f'segmentation="its name", e.g. segmentation="{others[0].GetName()}".')
    return choice


def _segments_in(seg_node, systems):
    """IDs of the segments that belong to any of these systems."""
    wanted = set()
    for s in systems:
        s = s.lower()
        if s == "all":
            wanted |= set(SYSTEMS) | {"other"}
        elif s == "organs":
            wanted |= (set(SYSTEMS) | {"other"}) - {"bones", "muscles"}
        elif s in SYSTEMS or s == "other":
            wanted.add(s)
        else:
            raise ValueError(f'Unknown system "{s}". Use one of: '
                             + ", ".join(list(SYSTEMS) + ["other", "organs", "all"]))
    seg = seg_node.GetSegmentation()
    ids = [seg.GetNthSegmentID(i) for i in range(seg.GetNumberOfSegments())]
    return [i for i in ids if _system_of(seg.GetSegment(i).GetName()) in wanted]


def mtm_systems(segmentation=None):
    """List the body systems in a segmentation (e.g. from TotalSegmentator) and the segments in each."""
    seg_node = _segmentation(segmentation)
    seg = seg_node.GetSegmentation()
    groups = {}
    for i in range(seg.GetNumberOfSegments()):
        name = seg.GetNthSegment(i).GetName()
        groups.setdefault(_system_of(name), []).append(name)
    print(f"{seg_node.GetName()}: {seg.GetNumberOfSegments()} segments")
    for system in list(SYSTEMS) + ["other"]:
        if system in groups:
            print(f"  {system} ({len(groups[system])}): {', '.join(sorted(groups[system]))}")
    print('Groups: "organs" (everything except bones and muscles), "all".')


def mtm_show(*systems, segmentation=None):
    """Show only the segments of these systems, e.g. mtm_show("bones") or mtm_show("cardiovascular", "respiratory")."""
    seg_node = _segmentation(segmentation)
    show = set(_segments_in(seg_node, systems or ["all"]))
    disp = seg_node.GetDisplayNode()
    disp.SetVisibility(True)
    seg = seg_node.GetSegmentation()
    for i in range(seg.GetNumberOfSegments()):
        sid = seg.GetNthSegmentID(i)
        disp.SetSegmentVisibility(sid, sid in show)
    print(f"Showing {len(show)} of {seg.GetNumberOfSegments()} segments of {seg_node.GetName()}.")


def mtm_models(folder, *systems, segmentation=None):
    """Make a model of each segment, in a folder (Data module) with this name, and hide the segmentation.
    mtm_models("Everything")         -> the segments you can see now
    mtm_models("Bones", "bones")     -> only the bones
    mtm_models("Organs", "organs")   -> everything except bones and muscles
    Running it again with the same folder name replaces that folder's models."""
    import vtk
    seg_node = _segmentation(segmentation)
    disp = seg_node.GetDisplayNode()
    if systems:
        ids = _segments_in(seg_node, systems)
    else:
        visible = vtk.vtkStringArray()
        disp.GetVisibleSegmentIDs(visible)
        ids = [visible.GetValue(i) for i in range(visible.GetNumberOfValues())]
    if not ids:
        raise RuntimeError("No segments to export. Show some segments, or name a system, e.g. \"bones\".")
    sh = slicer.mrmlScene.GetSubjectHierarchyNode()
    old = sh.GetItemChildWithName(sh.GetSceneItemID(), folder)
    if old:
        sh.RemoveItem(old)  # removes the old folder and its models
    folder_item = sh.CreateFolderItem(sh.GetSceneItemID(), folder)
    id_array = vtk.vtkStringArray()
    for i in ids:
        id_array.InsertNextValue(i)
    if not slicer.modules.segmentations.logic().ExportSegmentsToModels(seg_node, id_array, folder_item):
        raise RuntimeError("Slicer couldn't make the models.")
    disp.SetVisibility(False)
    print(f'Made {len(ids)} model{"" if len(ids) == 1 else "s"} in the folder "{folder}" and hid {seg_node.GetName()}.\n'
          "The models look exactly like the segmentation: they're copies. "
          "Editing the segmentation doesn't change them.")


def _models_in(folder):
    sh = slicer.mrmlScene.GetSubjectHierarchyNode()
    item = sh.GetItemChildWithName(sh.GetSceneItemID(), folder)
    if not item:
        raise RuntimeError(f'No folder named "{folder}" in the Data module. Make one with mtm_models("{folder}").')
    import vtk
    coll = vtk.vtkCollection()
    sh.GetDataNodesInBranch(item, coll, "vtkMRMLModelNode")
    return [coll.GetItemAsObject(i) for i in range(coll.GetNumberOfItems())]


def mtm_explode(name, folder="Organs", magnitude=2, seconds=6, hold=1):
    """The models in a folder fly apart, hold, and come back together. Saves name.mp4.
    magnitude: how far they fly (2 = three times as far from the center as they start)."""
    import numpy as np
    import vtk
    models = [m for m in _models_in(folder) if m.GetDisplayNode() and m.GetDisplayNode().GetVisibility()]
    if not models:
        raise RuntimeError(f'The models in "{folder}" are hidden. Show them (eye icon in Data), then try again.')
    mtm_restore_view()
    view, node = _view()
    rest, moves = [], []
    for m in models:
        b = [0.0] * 6
        m.GetRASBounds(b)
        rest.append(np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]))
        t = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLLinearTransformNode", "mtm explode")
        parent = m.GetParentTransformNode()
        if parent:
            t.SetAndObserveTransformNodeID(parent.GetID())
        m.SetAndObserveTransformNodeID(t.GetID())
        moves.append((m, t, parent))
    center = np.mean(rest, axis=0)
    fps = MTM["fps"]
    out_frames = int(round((seconds - hold) / 2 * fps))
    hold_frames = int(round(hold * fps))
    ease = [x * x * (3 - 2 * x) for x in np.linspace(0, 1, out_frames)]
    amounts = ease + [1.0] * hold_frames + ease[::-1]
    tmp = tempfile.mkdtemp(prefix="mtm_")
    logic = _capture_logic()
    try:
        for f, amount in enumerate(amounts):
            for (m, t, _), pos in zip(moves, rest):
                offset = magnitude * amount * (pos - center)
                mat = vtk.vtkMatrix4x4()
                for i in range(3):
                    mat.SetElement(i, 3, float(offset[i]))
                t.SetMatrixTransformToParent(mat)
            logic.captureImageFromView(view, os.path.join(tmp, f"img_{f:05d}.png"))
    finally:
        for m, t, parent in moves:
            m.SetAndObserveTransformNodeID(parent.GetID() if parent else None)
            slicer.mrmlScene.RemoveNode(t)
    return _encode(tmp, name)


# ---------- Animator playback ----------

def mtm_play(play=True, fps=60):
    """Play the Animator animation in the 3D view, like a video, using the Sequence browser toolbar.
    Finds the browser that drives the animation, plays it at 60 frames per second (Animator's speed),
    and loops. mtm_play(False) stops. Unused browsers (left over when the timeline span changes)
    are renamed "unused ..." so you can tell them apart."""
    w = getattr(slicer.modules, "AnimatorWidget", None)
    animation = w.animationSelector.currentNode() if w else None
    if animation is None:
        raise RuntimeError("Open the Animator module and choose your animation (Animation Node) first.")
    current = slicer.mrmlScene.GetNodeByID(animation.GetAttribute("Animator.sequenceBrowserNodeID") or "")
    if current is None:
        raise RuntimeError("This animation has no timeline yet. Click Create Snapshot Timeline first.")
    used = {slicer.mrmlScene.GetNodeByID(n.GetAttribute("Animator.sequenceBrowserNodeID") or "")
            for n in slicer.util.getNodesByClass("vtkMRMLScriptedModuleNode")
            if n.GetAttribute("ModuleName") == "Animation"}
    for b in slicer.util.getNodesByClass("vtkMRMLSequenceBrowserNode"):
        if b not in used and b.GetName().endswith("-Browser") and not b.GetName().startswith("unused "):
            b.SetName("unused " + b.GetName())
    toolbar = slicer.modules.sequences.toolBar()
    toolbar.setVisible(True)
    toolbar.setActiveBrowserNode(current)
    current.SetPlaybackRateFps(fps)
    current.SetPlaybackItemSkippingEnabled(True)  # skip frames if needed, to keep real time
    current.SetPlaybackLooped(True)
    current.SetPlaybackActive(play)
    print(f"{'Playing' if play else 'Stopped'} {current.GetName()} at {fps} fps. "
          + ("mtm_play(False) stops it." if play else ""))


print(__doc__)
