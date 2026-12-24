-- Small monochrome accents along the skinned dragon's animated centerline.
local Ink={}
local BLACK=Color3.fromRGB(8,8,11)
local WHITE=Color3.fromRGB(219,220,223)
local SPLAT="rbxassetid://93138557189628"
local STROKE="rbxassetid://15398097961"
local function carrier(parent,name)
 local p=Instance.new("Part") p.Name=name p.Size=Vector3.one*.1
 p.Anchored=true p.Transparency=1 p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false
 p.Parent=parent
 local a=Instance.new("Attachment") a.Parent=p
 return p,a
end
local function droplets(parent,name,color,size)
 local e=Instance.new("ParticleEmitter") e.Name=name e.Texture=SPLAT
 e.Color=ColorSequence.new(color) e.LightEmission=0 e.LightInfluence=.25
 e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,size*.35),NumberSequenceKeypoint.new(.15,size),NumberSequenceKeypoint.new(1,size*.12)})
 e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.18),NumberSequenceKeypoint.new(.6,.28),NumberSequenceKeypoint.new(1,1)})
 e.Lifetime=NumberRange.new(.32,.65) e.Speed=NumberRange.new(2.5,4.8)
 e.Drag=2 e.Acceleration=Vector3.new(0,-2.5,0)
 e.SpreadAngle=Vector2.new(48,48) e.EmissionDirection=Enum.NormalId.Back
 e.Rotation=NumberRange.new(-180,180) e.RotSpeed=NumberRange.new(-35,35)
 e.VelocityInheritance=.08 e.LockedToPart=false e.Rate=0 e.Enabled=true e.Parent=parent
 return e
end
function Ink.New(model,origin,k,impactPoint)
 local folder=Instance.new("Folder") folder.Name="InkAccents" folder.Parent=model
 local self={folder=folder,lanes={},ribbons={},lastTime=0}
 for i,d in {1.8,8,15,23} do
  local p,a=carrier(folder,"InkShedding_"..i)
  local e=droplets(a,"BlackInkDroplets",BLACK,i==1 and .85 or .7)
  local pale=droplets(a,"PaleDryBrushSpecks",WHITE,.2)
  table.insert(self.lanes,{part=p,ink=e,pale=pale,distance=d*k})
 end
 for i,d in {3,11,20} do
  local p,a=carrier(folder,"BrushWakeStart_"..i)
  local q,b=carrier(folder,"BrushWakeEnd_"..i)
  local beam=Instance.new("Beam") beam.Name="TornInkWake"
  beam.Attachment0=a beam.Attachment1=b beam.Texture=STROKE
  beam.Color=ColorSequence.new(i==2 and WHITE or BLACK)
  beam.LightEmission=0 beam.LightInfluence=.2 beam.FaceCamera=true
  beam.Width0=(i==2 and .22 or .85)*k beam.Width1=.025
  beam.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.32),NumberSequenceKeypoint.new(.5,.5),NumberSequenceKeypoint.new(1,1)})
  beam.Segments=16 beam.TextureMode=Enum.TextureMode.Stretch beam.TextureSpeed=.15
  beam.Enabled=false beam.Parent=a
  table.insert(self.ribbons,{p=p,q=q,beam=beam,distance=d*k,side=i==2 and -1 or 1,index=i})
 end
 local bp,ba=carrier(folder,"DragonChargeInkBurst")
 self.burstPart=bp self.burst=droplets(ba,"ChargeSplatters",BLACK,.95)
 self.burst.Speed=NumberRange.new(5,11) self.burst.Lifetime=NumberRange.new(.25,.48)
 local ip,ia=carrier(folder,"DragonImpactInk")
 self.impactPart=ip self.impact=droplets(ia,"ImpactSplatters",BLACK,1.1)
 self.impact.Speed=NumberRange.new(6,17) self.impact.SpreadAngle=Vector2.new(180,180)
 self.impact.Acceleration=Vector3.new(0,-18,0) self.impact.Lifetime=NumberRange.new(.35,.7)
 -- Reuse the authored flipbooks rather than treating their atlases as static sprites.
 local templates=script.Parent:WaitForChild("DragonInkAssetTemplates")
 local gp,ga=carrier(folder,"AuthoredInkGust")
 local gust=templates.Gust:Clone() gust.Name="InkGustFlipbook" gust.Enabled=false gust.Rate=0
 gust.Color=ColorSequence.new(BLACK) gust.LightEmission=0 gust.LightInfluence=.2
 gust.Lifetime=NumberRange.new(.45,.6) gust.Size=NumberSequence.new(6)
 gust.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.5),NumberSequenceKeypoint.new(.5,.65),NumberSequenceKeypoint.new(1,1)})
 gust.Speed=NumberRange.new(0) gust.LockedToPart=false gust.Parent=ga
 local slash=templates.Slash:Clone() slash.Name="ChargeBrushCrescent" slash.Enabled=false slash.Rate=0
 slash.Color=ColorSequence.new(WHITE) slash.LightEmission=0 slash.LightInfluence=.25
 slash.Lifetime=NumberRange.new(.3,.38) slash.Size=NumberSequence.new(5.5)
 slash.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.25),NumberSequenceKeypoint.new(1,1)})
 slash.Speed=NumberRange.new(0) slash.Parent=ba
 local authoredImpact=templates.Impact:Clone() authoredImpact.Name="AuthoredInkImpact" authoredImpact.Enabled=false authoredImpact.Rate=0
 authoredImpact.Color=ColorSequence.new(BLACK) authoredImpact.LightEmission=0 authoredImpact.LightInfluence=.2
 authoredImpact.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,4),NumberSequenceKeypoint.new(1,11)})
 authoredImpact.Lifetime=NumberRange.new(.45,.65) authoredImpact.Speed=NumberRange.new(0)
 authoredImpact.Orientation=Enum.ParticleOrientation.FacingCamera
 authoredImpact.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.25),NumberSequenceKeypoint.new(.7,.6),NumberSequenceKeypoint.new(1,1)})
 authoredImpact.Parent=ia
 local history={} local wake={}
 for lane=1,3 do
  for segment=1,5 do
   local p,a=carrier(folder,"PaintedWakeStart") local q,b=carrier(folder,"PaintedWakeEnd")
   local beam=Instance.new("Beam") beam.Name="DragonInkTrail"
   beam.Attachment0=a beam.Attachment1=b beam.FaceCamera=true beam.Segments=20
   beam.Texture=lane==2 and "rbxassetid://12251461261" or "rbxassetid://15398097961"
   beam.TextureMode=Enum.TextureMode.Stretch beam.TextureSpeed=0
   beam.Color=ColorSequence.new(lane==2 and WHITE or BLACK)
   beam.LightEmission=0 beam.LightInfluence=.1
   beam.Enabled=false beam.Parent=a
   table.insert(wake,{p=p,q=q,beam=beam,lane=lane,segment=segment})
  end
 end
 local function tangentFrame(position,tangent)
  local right=tangent.Magnitude>.001 and -tangent.Unit or Vector3.zAxis
  local up=Vector3.yAxis-right*right.Y
  if up.Magnitude<.01 then up=Vector3.xAxis else up=up.Unit end
  return CFrame.fromMatrix(position,right,up)
 end
 local fp,fa=carrier(folder,"BrushInkOrigin") local ep,ea=carrier(folder,"DragonInkOrigin")
 local feed=Instance.new("Beam") feed.Name="BrushPaintsDragon" feed.Attachment0=fa feed.Attachment1=ea
 feed.Texture="rbxassetid://12251461261" feed.TextureMode=Enum.TextureMode.Stretch
 feed.Color=ColorSequence.new(BLACK) feed.LightEmission=0 feed.LightInfluence=.15
 feed.FaceCamera=true feed.Segments=24 feed.Width0=.15 feed.Width1=1.25
 feed.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.12),NumberSequenceKeypoint.new(.7,.3),NumberSequenceKeypoint.new(1,.65)})
 feed.Enabled=false feed.Parent=fa
 local gather=droplets(fa,"BrushTipInkGather",BLACK,.48) gather.Speed=NumberRange.new(.3,1.2)
 gather.Acceleration=Vector3.new(0,2,0) gather.Lifetime=NumberRange.new(.18,.3)
 local mane={}
 for i=1,6 do
  local p,a=carrier(folder,"InkManeRoot") local q,b=carrier(folder,"InkManeTip")
  local beam=Instance.new("Beam") beam.Name="FlowingBrushMane" beam.Attachment0=a beam.Attachment1=b
  beam.Texture=STROKE beam.TextureMode=Enum.TextureMode.Stretch beam.FaceCamera=true beam.Segments=20
  beam.Width0=(i%3==0 and .2 or .58)*k beam.Width1=.025
  beam.Color=ColorSequence.new(i%3==0 and WHITE or BLACK)
  beam.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.1),NumberSequenceKeypoint.new(.6,.4),NumberSequenceKeypoint.new(1,1)})
  beam.LightEmission=0 beam.LightInfluence=.25 beam.Enabled=false beam.Parent=a
  table.insert(mane,{p=p,q=q,beam=beam,i=i,side=i<=3 and -1 or 1})
 end
 function self:Update(t,visibility,at,headFrame,tip)
  if t<self.lastTime then table.clear(history) end
  local charge=t>=4.20 and t<4.4
  for i,lane in self.lanes do
   local point,forward=at(lane.distance)
   local frame=CFrame.lookAt(point,point+forward.Unit)
   lane.part.CFrame=origin*frame*CFrame.new((i%2==0 and -1 or 1)*.65*k,.95*k,0)
   local shedding=(t>.85 and t<4.65) and visibility or 0
   lane.ink.Rate=(charge and 16 or 10)*shedding
   lane.pale.Rate=3*shedding
  end
  for _,r in self.ribbons do
   local point,forward=at(r.distance)
   local tail,tailForward=at(r.distance+3.4*k)
   local frame=CFrame.lookAt(point,point+forward.Unit)
   local tailFrame=CFrame.lookAt(tail,tail+tailForward.Unit)
   local flutter=math.sin(t*4-r.index)*.12
   local offset=Vector3.new(r.side*(1.15+flutter)*k,.65*k,0)
   r.p.CFrame=origin*frame*CFrame.new(offset)
   r.q.CFrame=origin*tailFrame*CFrame.new(offset*1.5)
   -- Cubic beam tangents follow the curve instead of drawing polygonal trails.
   r.p.CFrame=CFrame.fromMatrix(r.p.Position,-origin:VectorToWorldSpace(forward.Unit),Vector3.yAxis)
   r.q.CFrame=CFrame.fromMatrix(r.q.Position,-origin:VectorToWorldSpace(tailForward.Unit),Vector3.yAxis)
   r.beam.CurveSize0=1.1*k r.beam.CurveSize1=1.1*k
   r.beam.Enabled=visibility>.6 and t<4.7
  end
  self.burstPart.CFrame=origin*headFrame*CFrame.new(0,.15,1.2*k)
  self.impactPart.CFrame=impactPoint and CFrame.new(impactPoint) or origin*CFrame.new(0,-2.5,-45)
  gp.CFrame=origin*headFrame*CFrame.new(0,-.3,2*k)
  local headWorld=origin*headFrame
  if tip then
   local finish=headWorld.Position local direction=finish-tip
   fp.CFrame=tangentFrame(tip,-direction)
   ep.CFrame=tangentFrame(finish,-headWorld.LookVector)
   feed.CurveSize0=direction.Magnitude*.3 feed.CurveSize1=direction.Magnitude*.2
   feed.Enabled=t>.55 and t<1.55 and visibility>.05
   gather.Rate=t>.15 and t<.85 and 24 or 0
  else feed.Enabled=false gather.Rate=0 end
  for _,m in mane do
   local row=(m.i-1)%3
   local flutter=math.sin(t*4.5-row*.8)*.22
   local root=headWorld:PointToWorldSpace(Vector3.new(m.side*(.7+row*.12)*k,(.45+row*.25)*k,.3*k))
   local finish=headWorld:PointToWorldSpace(Vector3.new(m.side*(1.25+row*.25+flutter)*k,(.4+flutter)*k,(3.2+row*.65)*k))
   m.p.CFrame=tangentFrame(root,-headWorld.LookVector)
   m.q.CFrame=tangentFrame(finish,-headWorld.LookVector+Vector3.yAxis*flutter)
   m.beam.CurveSize0=1.3*k m.beam.CurveSize1=1.1*k
   m.beam.Enabled=visibility>.5 and t<4.75
  end
  -- A short history produces a fading painted wake behind the tail.
  -- Curved Beams join the samples; no wide polygonal Trail quads.
  local tail,tailForward=at(29*k)
  local tailWorld=origin:PointToWorldSpace(tail)
  if #history==0 or t-history[#history].time>.008 then
   table.insert(history,{time=t,point=tailWorld,forward=origin:VectorToWorldSpace(tailForward)})
  end
  while #history>2 and history[2].time<t-.8 do table.remove(history,1) end
  local function ago(age)
   local target=t-age
   for i=#history,2,-1 do
    local b,a=history[i],history[i-1]
    if target>=a.time then
     local u=math.clamp((target-a.time)/math.max(.00001,b.time-a.time),0,1)
     return a.point:Lerp(b.point,u),a.forward:Lerp(b.forward,u)
    end
   end
   return history[1].point,history[1].forward
  end
  for _,r in wake do
   local age=(r.segment-1)*.115
   local p,forward=ago(age) local q,qForward=ago(age+.115)
   local side=r.lane==1 and -1 or (r.lane==3 and 1 or 0)
   local offset=Vector3.yAxis*.1+origin.RightVector*side*.28
   r.p.CFrame=tangentFrame(p+offset,forward)
   r.q.CFrame=tangentFrame(q+offset,qForward)
   local length=(p-q).Magnitude
   r.beam.CurveSize0=length/3 r.beam.CurveSize1=length/3
   local strength=1-age/.7
   local width=(r.lane==2 and .32 or 1.55)*k
   r.beam.Width0=width*strength r.beam.Width1=width*math.max(.03,strength-.16)
   local alpha=math.clamp(.16+age*.95+(1-visibility),0,1)
   r.beam.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,alpha),NumberSequenceKeypoint.new(1,math.min(1,alpha+.11))})
   r.beam.Enabled=t>.85 and t<4.85 and visibility>.2 and length>.035
  end
  if self.lastTime<1 and t>=1 and t<1.3 then gust:Emit(1) end
  if self.lastTime<4.20 and t>=4.20 and t<4.4 then self.burst:Emit(28) gust:Emit(2) slash:Emit(1) end
  if self.lastTime<4.4 and t>=4.4 and t<4.7 then self.impact:Emit(40) authoredImpact:Emit(2) end
  self.lastTime=t
 end
 return self
end
return Ink



