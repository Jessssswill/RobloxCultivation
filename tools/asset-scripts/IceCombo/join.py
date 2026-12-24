# blender -b --factory-startup -P join.py -- <out.mp4> <framesdir>:<repeat> ... : clips one after the other; repeat 1 = full speed, 3 = slow
import bpy, sys, glob
a = sys.argv[sys.argv.index("--")+1:]; sc = bpy.context.scene; se = sc.sequence_editor_create(); at = 1; r = sc.render
for i, x in enumerate(a[1:]):
    d, n = x.rsplit(":", 1); F = sorted(glob.glob(d+"/f_*.png")); Q = [f for f in F for _ in range(int(n))]+[F[-1]]*20
    s = se.strips.new_image("c%d" % i, Q[0], 1, at, fit_method="ORIGINAL"); [s.elements.append(f.replace("\\", "/").split("/")[-1]) for f in Q[1:]]; print("clip", x.split("/")[-1], "from %.1f s" % ((at-1)/60)); at += len(Q)
im = bpy.data.images.load(F[0]); r.resolution_x, r.resolution_y = im.size; r.resolution_percentage, r.fps = 100, 60; sc.frame_start, sc.frame_end = 1, at-1; sc.view_settings.view_transform = "Standard"; print("frames", at-1)
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.filepath = a[0]; bpy.ops.render.render(animation=True)
