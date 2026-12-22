# blender -b -P encode.py -- framesdir out.mp4 [every: also save a sheet of frames start,step,count,cols]
import bpy, sys, os, glob, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; F = sorted(glob.glob(a[0] + "/f_*.png")); sc = bpy.context.scene
im = bpy.data.images.load(F[0]); w, h = im.size
se = sc.sequence_editor_create(); st = se.strips if hasattr(se, "strips") else se.sequences
s = st.new_image("f", F[0], 1, 1, fit_method="ORIGINAL")
for f in F[1:]: s.elements.append(os.path.basename(f))
s.frame_final_duration = len(F)
r = sc.render; r.resolution_x, r.resolution_y, r.fps = w, h, 30; sc.frame_start, sc.frame_end = 1, len(F); sc.view_settings.view_transform = "Standard"
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.filepath = a[1]
bpy.ops.render.render(animation=True)
