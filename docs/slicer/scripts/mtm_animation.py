"""MtM animation helpers for 3D Slicer (Muddling through Medical Imaging).

Load it in Slicer's Python console (View > Python Console), then type:

    mtm_setup()                         # 3D view only, black background, front view, finds ffmpeg
    mtm_lock()                          # 3D view in its own window, locked at 1280 x 720 (needs SlicerMorph)
    mtm_zoom(1.2)                       # zoom in a little more (0.8 zooms out)
    mtm_save_view()                     # remember the camera (after you move it by hand)
    mtm_turn(90)                        # turn the view 90 degrees (for Animator keyframes)
    mtm_rotate("body")                  # one full turn -> body.mp4
    mtm_sweep("slices")                 # axial slice sweeps through the 3D view -> slices.mp4
    mtm_join(["body", "skeleton"])      # join clips with cross-fades -> movie.mp4

Every video is 1920 x 1080 at 30 frames per second, saved in
Documents/MtM Animations (change it with mtm_folder("...")).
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


print(__doc__)
