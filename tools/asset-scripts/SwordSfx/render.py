# blender -b file.blend --python render.py -- <framesdir> <part> <parts> [every|f1,f2,..]     frames as png; or: -- encode <framesdir> <out.mp4>
import bpy, sys, os, glob
a = sys.argv[sys.argv.index("--")+1:]; sc = bpy.context.scene; r = sc.render; CUTS = tuple(sc.get("cuts", ()))     # around the camera cut blur would smear both shots together
if a[0] == "encode":
    F = sorted(glob.glob(a[1]+"/f_*.png")); st = sc.sequence_editor.strips; s = st.new_image("video", F[0], 12, 0, fit_method="ORIGINAL")
    for f in F[1:]: s.elements.append(os.path.basename(f))
    s.frame_final_duration = len(F); sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; r.use_motion_blur = False
    if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"; g = r.ffmpeg; g.format = "MPEG4"; g.codec = "H264"; g.constant_rate_factor = "HIGH"; g.audio_codec = "AAC"; g.audio_bitrate = 320; g.audio_channels = "STEREO"; r.filepath = a[2]; bpy.ops.render.render(animation=True)
    bpy.ops.sound.mixdown(filepath=a[2].replace(".mp4", "_mix.wav"), container="WAV", codec="PCM", format="S16")
else:
    os.makedirs(a[0], exist_ok=True); p, n = int(a[1]), int(a[2]); L = [int(v) for v in a[3].split(",")] if len(a) > 3 and "," in a[3] else range(p, sc.frame_end+1, n)
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.compression = 15
    for f in L:
        r.filepath = "%s/f_%04d.png" % (a[0], f)
        if not os.path.exists(r.filepath): sc.frame_set(f); r.use_motion_blur = f not in CUTS; bpy.ops.render.render(write_still=True)     # can be stopped and resumed
