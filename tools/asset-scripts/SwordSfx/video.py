"""Puts the sounds under finished frames, no 3D scene needed (mix in 10 s, video in about 1-2 minutes):  blender -b --factory-startup --python-exit-code 1 --python video.py -- <bank> <out.mp4> <out.blend> <frames air> <frames dummies>
Three combos: air (only the swings, so the blade can be judged alone), hide dummy, scale dummy. Frames come from render.py: the first 246 of scene.py v3 (combo in the air) and the 600 of the current one.
"""
import bpy, sys, os, json, glob
BANK, OUT, BLEND, AIR, DUM = sys.argv[sys.argv.index("--")+1:]; bank = json.load(open(BANK+"/bank.json")); FPS, CUT = 60, 246; O = CUT/FPS; MASTER = -3.7
sc = bpy.context.scene; sc.render.fps = FPS; st = sc.sequence_editor_create().strips; sc.sync_mode = "AUDIO_SYNC"; sc.render.ffmpeg.audio_mixrate = 48000; LOG = []
F = [glob.glob(AIR+"/f_*.png"), glob.glob(DUM+"/f_*.png")]; F = [sorted(F[0])[:CUT], sorted(F[1])]; at = 0
for i, fs in enumerate(F):
    s = st.new_image("gambar %d" % (i+1), fs[0], 14, at, fit_method="ORIGINAL"); [s.elements.append(os.path.basename(f)) for f in fs[1:]]; s.frame_final_duration = len(fs); at += len(fs)
sc.frame_start, sc.frame_end = 0, at-1; r = sc.render; r.resolution_x, r.resolution_y = 1280, 720; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
def snd(name, ch, t, gain, label): s = st.new_sound(label, os.path.join(BANK, name+".wav"), ch, 1); s.sound.pack(); s.frame_start = (t-bank.get(name, {"at": 0})["at"])*FPS; s.volume = 10**((gain+MASTER)/20); LOG.append((label, round(t, 3)))
N = ("_1", "_2", "_3", "_heavy"); SW = ("swing_down", "swing_up", "swing_spin", "swing_thrust"); snd("udara_malam", 1, 0, 0, "udara malam 1"); snd("udara_malam", 12, 9, -1, "udara malam 2")
for c, (ts, rec) in enumerate((((1.05, 1.521, 2.135, 2.767), 3.502), ([O+t for t in (1.05, 1.521, 2.135, 2.767)], O+3.502), ([O+t for t in (5.7, 6.171, 6.785, 7.417)], O+8.152))):
    for k, t in enumerate(ts):
        snd(SW[k], 2+k % 3, t, -3 if c else -1.5, "ayunan %d" % (k+1)); sc.timeline_markers.new(("kena %d" if c else "ayun %d") % (k+1), frame=round(t*FPS))
        if c: snd("hit"+N[k], 5+k % 3, t, (-3.5, -3.5, -2.5, -1.5)[k], "hantaman %d" % (k+1)); snd("ice"+N[k], 8+k % 2, t, (0, 0, 0, .5)[k]-(4 if c == 1 else 0), "es %d" % (k+1))     # the ice steps back on flesh, or it hides the cut
        if c == 1: snd("flesh"+N[k], 10+k % 2, t, 0, "bacok %d" % (k+1))
        if c == 2: snd("scale"+N[k], 10+k % 2, t, -7, "sisik %d" % (k+1))
    snd("recover", 13, rec, -3, "balik siap %d" % (c+1))
g = r.image_settings
if hasattr(g, "media_type"): g.media_type = "VIDEO"
g.file_format = "FFMPEG"; f = r.ffmpeg; f.format = "MPEG4"; f.codec = "H264"; f.constant_rate_factor = "HIGH"; f.audio_codec = "AAC"; f.audio_bitrate = 320; f.audio_channels = "STEREO"; r.filepath = OUT
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True); bpy.ops.sound.mixdown(filepath=OUT.replace(".mp4", "_mix.wav"), container="WAV", codec="PCM", format="S16"); print("SND", at, LOG, flush=True)     # the mix comes first: check it while the video is still encoding
if OUT.endswith(".mp4"): bpy.ops.render.render(animation=True)
