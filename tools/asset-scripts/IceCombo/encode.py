# blender -b --factory-startup -P encode.py -- <framesdir> <out.mp4> [second framesdir]: twice at full speed, once at 0.3x, then the second angle at 0.3x
import bpy, sys, os, glob, shutil
a = sys.argv[sys.argv.index("--")+1:]; F = sorted(glob.glob(a[0]+"/f_*.png")); sc = bpy.context.scene; im = bpy.data.images.load(F[0]); w, h = im.size
Q = (F+[F[-1]]*24)*2+[f for f in F for _ in range(3)]+[F[-1]]*30
if len(a) > 2:
    G = [shutil.copy(f, a[0]+"/g_"+os.path.basename(f)) for f in sorted(glob.glob(a[2]+"/f_*.png"))]; Q += [f for f in G for _ in range(3)]+[G[-1]]*30
s = sc.sequence_editor_create().strips.new_image("f", Q[0], 1, 1, fit_method="ORIGINAL")
for f in Q[1:]: s.elements.append(os.path.basename(f))
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = w, h, 100, 60; sc.frame_start, sc.frame_end = 1, len(Q); sc.view_settings.view_transform = "Standard"; print("frames", len(Q))
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.filepath = a[1]; bpy.ops.render.render(animation=True)
