# skill V reference video re-timed to the clock the game uses (slow motion through the enemy)
import bpy,sys
V,O=sys.argv[sys.argv.index('--')+1:]; LEAD,LEN=.8,10.4; F=60
W=[(1.9,1.9),(2.02,1.966),(2.32,1.998),(2.4,2.02),(2.78,2.2),(3.3,2.62)]; SL=[1]
for i in range(1,5): a,b,c=W[i-1:i+2]; d0=(b[1]-a[1])/(b[0]-a[0]); d1=(c[1]-b[1])/(c[0]-b[0]); SL.append(2*d0*d1/(d0+d1))
SL.append(1)
def warp(t):
    if t<=1.9: return t
    if t>=3.3: return t-.68
    for i in range(5):
        a,b=W[i],W[i+1]
        if t<=b[0]:
            h=b[0]-a[0];u=(t-a[0])/h; return (2*u**3-3*u*u+1)*a[1]+(u**3-2*u*u+u)*h*SL[i]+(3*u*u-2*u**3)*b[1]+(u**3-u*u)*h*SL[i+1]
s=bpy.context.scene; q=s.sequence_editor_create().strips; m=q.new_movie('v',V,1,1); n=int(LEN*F)
r=s.render; r.fps=F; r.resolution_x,r.resolution_y=960,540; s.view_settings.view_transform='Standard'; s.frame_start=1; s.frame_end=n
e=q.new_effect(name='sp',type='SPEED',channel=2,length=n,frame_start=1,input1=m) if 'input1' in bpy.types.StripsTopLevel.bl_rna.functions['new_effect'].parameters else q.new_effect('sp','SPEED',2,1,n,seq1=m)
e.speed_control='FRAME_NUMBER'; e.use_frame_interpolate=True
for f in range(n):
    t=f/F-LEAD; v=(3+warp(t))*F; e.speed_frame_number=v if 1.9<t<3.3 else round(v); e.keyframe_insert('speed_frame_number',frame=f+1)
try: r.image_settings.media_type='VIDEO'
except Exception: pass
r.image_settings.file_format='FFMPEG'; g=r.ffmpeg; g.format='MPEG4'; g.codec='H264'; g.constant_rate_factor='HIGH'; g.gopsize=15; g.audio_codec='NONE'; r.filepath=O; r.use_file_extension=False
bpy.ops.render.render(animation=True); print('SELESAI',n)
