# blender -b --factory-startup -P join.py -- <framesdir> <style> <out.mp4>: front view left, game camera right, twice through
import bpy, sys, os, glob
a = sys.argv[sys.argv.index("--")+1:]; sc = bpy.context.scene; ed = sc.sequence_editor_create().strips; r = sc.render; W = 520; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 2*W, W, 100, 60
for ch, (v, x) in enumerate((("front", -W/2), ("cam", W/2)), 1):
    F = sorted(glob.glob("%s/%s_%s/*.jpg" % (a[0], a[1], v)))*2; s = ed.new_image(v, F[0], ch, 1, fit_method="ORIGINAL"); [s.elements.append(os.path.basename(f)) for f in F[1:]]; s.transform.offset_x = x; s.blend_type = "ALPHA_OVER"
sc.frame_start, sc.frame_end = 1, len(F); sc.view_settings.view_transform = "Standard"; i = r.image_settings
if hasattr(i, "media_type"): i.media_type = "VIDEO"
i.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.filepath = a[2]; bpy.ops.render.render(animation=True); print("frames", len(F))
