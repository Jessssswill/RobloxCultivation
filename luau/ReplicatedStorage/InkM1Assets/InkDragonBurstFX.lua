local Burst={}
local function part(parent,name)
 local p=Instance.new("Part") p.Name=name p.Size=Vector3.one*.1 p.Transparency=1
 p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false p.Parent=parent
 local a=Instance.new("Attachment") a.Parent=p return p,a
end
local function beam(parent,a,b,white,width)
 local o=Instance.new("Beam") o.Attachment0=a o.Attachment1=b o.FaceCamera=true o.Segments=16
 o.Texture=white and "rbxassetid://12251461261" or "rbxassetid://15398097961"
 o.TextureMode=Enum.TextureMode.Stretch o.Color=ColorSequence.new(white and Color3.fromRGB(232,235,239) or Color3.fromRGB(7,7,10))
 o.LightEmission=white and .1 or 0 o.LightInfluence=.15 o.Width0=width o.Width1=width o.Enabled=false o.Parent=parent
 return o
end
local function ring(parent,name,white,width)
 local r={points={},beams={}}
 for i=1,12 do local p,a=part(parent,name) r.points[i]={part=p,attachment=a} end
 for i=1,12 do r.beams[i]=beam(parent,r.points[i].attachment,r.points[i%12+1].attachment,white,width) end
 return r
end
local function updateRing(r,center,radius,alpha,rotation,tilt)
 tilt=tilt or CFrame.identity
 for i,v in r.points do
  local angle=(i-1)/12*math.pi*2+rotation
  local point=center+tilt:VectorToWorldSpace(Vector3.new(math.cos(angle)*radius,0,math.sin(angle)*radius))
  local tangent=tilt:VectorToWorldSpace(Vector3.new(-math.sin(angle),0,math.cos(angle)))
  v.part.CFrame=CFrame.fromMatrix(point,tangent,tilt.UpVector)
  local b=r.beams[i] b.CurveSize0=radius*4/3*math.tan(math.pi/24) b.CurveSize1=b.CurveSize0
  b.Transparency=NumberSequence.new(math.clamp(alpha,0,1)) b.Enabled=alpha<.99
 end
end
function Burst.New(model,origin,providedImpact)
 local folder=Instance.new("Folder") folder.Name="DragonBurstFX" folder.Parent=model
 local summon=ring(folder,"SummoningInkArc",false,.7)
 local orbit=ring(folder,"AscendingInkOrbit",false,.25)
 local orbitWhite=ring(folder,"PaleOrbitEdge",true,.08)
 local impact=ring(folder,"InkShockwave",false,1.7)
 local rim=ring(folder,"WhiteShockEdge",true,.3)
 local streaks={}
 for i=1,8 do
  local p,a=part(folder,"ChargeSpeedStroke") local q,b=part(folder,"ChargeSpeedStrokeEnd")
  local line=beam(folder,a,b,i%3==0,.12+(i%3)*.09) line.Width1=.01
  table.insert(streaks,{p=p,q=q,line=line,i=i})
 end
 local impactPoint=providedImpact or origin:PointToWorldSpace(Vector3.new(0,-2.5,-45))
 local ray=RaycastParams.new() ray.FilterType=Enum.RaycastFilterType.Exclude ray.FilterDescendantsInstances={model}
 local hit=workspace:Raycast(impactPoint+Vector3.yAxis*(providedImpact and .3 or 12),-Vector3.yAxis*(providedImpact and 1 or 40),ray)
 if providedImpact then impactPoint=providedImpact+Vector3.yAxis*.15
 elseif hit then impactPoint=hit.Position+Vector3.yAxis*.15 end
 local p,a=part(folder,"InkExplosion") p.CFrame=CFrame.new(impactPoint+Vector3.yAxis*2)
 local clouds={}
 for i=1,2 do
  local e=script.Parent.DragonInkAssetTemplates.Impact:Clone() e.Name="InkExplosionLayer" e.Enabled=false e.Rate=0
  e.Color=ColorSequence.new(i==1 and Color3.fromRGB(7,7,10) or Color3.fromRGB(225,228,232))
  e.LightEmission=0 e.LightInfluence=.15 e.Speed=NumberRange.new(0) e.Lifetime=NumberRange.new(.45,.65)
  e.Orientation=Enum.ParticleOrientation.FacingCamera
  e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,i==1 and 7 or 5),NumberSequenceKeypoint.new(.35,i==1 and 21 or 15),NumberSequenceKeypoint.new(1,i==1 and 28 or 20)})
  e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.15),NumberSequenceKeypoint.new(.5,.35),NumberSequenceKeypoint.new(1,1)})
  e.Parent=a clouds[i]=e
 end
 local splash={}
 for i=1,10 do
  local p,a=part(folder,"ImpactBrushStroke") local q,b=part(folder,"ImpactBrushStrokeTip")
  local line=beam(folder,a,b,i%4==0,i%4==0 and .5 or 1.5) line.Width1=.025
  splash[i]={p=p,q=q,line=line,i=i}
 end
 local last=0
 local rubble={} local rng=Random.new(937)
 local ground=hit and hit.Instance
 local rockColor=ground and ground:IsA("BasePart") and ground.Color or Color3.fromRGB(67,65,61)
 local rockMaterial=hit and hit.Material or Enum.Material.Slate
 for i=1,22 do
  local p=Instance.new("Part") p.Name="SlamRubble" p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
  p.Material=rockMaterial p.Color=rockColor:Lerp(Color3.fromRGB(18,18,20),.28)
  local scale=i%4==0 and 1.5 or .75
  p.Size=Vector3.new(rng:NextNumber(.7,1.5),rng:NextNumber(.45,1),rng:NextNumber(.7,1.6))*scale
  p.Transparency=1 p.Parent=folder
  local angle=i/22*math.pi*2+rng:NextNumber(-.12,.12)
  rubble[i]={p=p,angle=angle,radius=rng:NextNumber(5,14),height=rng:NextNumber(1.5,5),spin=Vector3.new(rng:NextNumber(-3,3),rng:NextNumber(-3,3),rng:NextNumber(-3,3))}
 end
 return {Update=function(_,t,head)
  local appear=math.clamp((t-.55)/.3,0,1) local dissolve=math.clamp((t-2.8)/.45,0,1)
  updateRing(summon,origin:PointToWorldSpace(Vector3.new(0,-2.6,0)),5+appear*4,.3+.7*math.max(1-appear,dissolve),-t*1.3)
  local orbitFade=math.max(1-math.clamp((t-.65)/.5,0,1),math.clamp((t-2.85)/.45,0,1))
  updateRing(orbit,origin:PointToWorldSpace(Vector3.new(0,3.2,-3)),5.7,.4+.6*orbitFade,t*1.4,origin.Rotation*CFrame.Angles(.38,0,.25))
  updateRing(orbitWhite,origin:PointToWorldSpace(Vector3.new(0,5.5,-4)),6.5,.45+.55*orbitFade,-t*1.3,origin.Rotation*CFrame.Angles(-.24,0,-.18))
  local age=t-4.4 local u=math.clamp(age/.55,0,1)
  local alpha=age>=0 and (.15+.85*u) or 1
  for _,r in rubble do
   local travel=math.clamp(age/.55,0,1) local lift=r.height*math.sin(travel*math.pi)
   local radius=1+r.radius*(1-(1-travel)^3)
   local offset=Vector3.new(math.cos(r.angle)*radius,lift-r.p.Size.Y*.15,math.sin(r.angle)*radius)
   r.p.CFrame=CFrame.new(impactPoint+offset)*CFrame.Angles(r.spin.X*travel,r.spin.Y*travel,r.spin.Z*travel)
   r.p.Transparency=age<0 and 1 or math.clamp((age-.85)/.45,0,1)
  end
  updateRing(impact,impactPoint,2+19*(1-(1-u)^3),alpha,.3)
  updateRing(rim,impactPoint+Vector3.yAxis*.05,2.3+20*(1-(1-u)^3),math.min(1,alpha+.15),.3)
  for _,s in splash do
   local angle=s.i/10*math.pi*2
   local axis=origin.RightVector*math.cos(angle)+Vector3.yAxis*(math.sin(angle)*.72+.3)+origin.LookVector*math.sin(angle*3)*.25
   local center=impactPoint+Vector3.yAxis*2.4
   local reach=(6+(s.i%4)*2.6)*(1-(1-u)^3)
   s.p.CFrame=CFrame.new(center+axis*.8)
   s.q.CFrame=CFrame.new(center+axis*reach)
   s.line.Transparency=NumberSequence.new(math.clamp(.08+u*.92,0,1))
   s.line.Enabled=age>=0 and age<.55
  end
  for _,s in streaks do
   local angle=s.i/8*math.pi*2 local radius=2.8+(s.i%3)*.65
   local offset=Vector3.new(math.cos(angle)*radius,math.sin(angle)*radius,0)
   local length=7+(s.i%4)*2
   s.p.CFrame=head*CFrame.new(offset+Vector3.new(0,0,2))
   s.q.CFrame=head*CFrame.new(offset*1.15+Vector3.new(0,0,length))
   s.line.Transparency=NumberSequence.new(.18)
   s.line.Enabled=t>=4.20 and t<4.4
  end
  if last<4.4 and t>=4.4 then clouds[1]:Emit(2) clouds[2]:Emit(1) end
  last=t
 end}
end
return Burst



