local Tween=game:GetService("TweenService")
local Debris=game:GetService("Debris")
local VFX={}
local cache
local resources={}
local building=false

local mirroredMeshes={}
local function reflectCF(c)
 local x,y,z,a,b,d,e,f,g,h,i,j=c:GetComponents()
 return CFrame.new(-x,y,z,a,-b,-d,-e,f,g,-h,i,j)
end
local function reflectVector(v) return Vector3.new(-v.X,v.Y,v.Z) end
local function mirrorGeometry(part)
 if part:IsA("MeshPart") then
  local replacement=Instance.new("Part")
  replacement.Name=part.Name replacement.Size=part.Size replacement.CFrame=part.CFrame
  replacement.Color=part.Color replacement.Material=part.Material replacement.Transparency=part.Transparency
  replacement.Anchored=true replacement.CanCollide=false replacement.CanTouch=false replacement.CanQuery=false replacement.CastShadow=false
  for name,value in part:GetAttributes() do replacement:SetAttribute(name,value) end
  local mesh=Instance.new("SpecialMesh") mesh.MeshType=Enum.MeshType.FileMesh
  mesh.MeshId=part.MeshId mesh.TextureId=part.TextureID
  local size=part.MeshSize
  mesh.Scale=Vector3.new(-part.Size.X/math.max(.0001,size.X),part.Size.Y/math.max(.0001,size.Y),part.Size.Z/math.max(.0001,size.Z))
  mesh.Parent=replacement
  for _,child in part:GetChildren() do child.Parent=replacement end
  replacement.Parent=part.Parent part:Destroy()
  replacement:SetAttribute("MirroredGeometry",true)
  return replacement
 else
  for _,mesh in part:GetChildren() do if mesh:IsA("SpecialMesh") then mesh.Scale=reflectVector(mesh.Scale) mesh.Offset=reflectVector(mesh.Offset) end end
 end
 return part
end
local INK=Color3.fromRGB(15,12,22)
local EDGE=Color3.fromRGB(157,149,169)
local function prepare(p)
 p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false
 p.Material=Enum.Material.SmoothPlastic p.Color=INK
 return p
end
function VFX.Build()
 if cache and cache.Parent then return cache end
 if building then repeat task.wait() until not building return cache end
 local existing=script.Parent:FindFirstChild("OriginalInkVFX_Runtime")
 if existing then cache=existing return cache end
 building=true
 local library=Instance.new("Folder") library.Name="InkOriginalVFX"
 local blot=Content.fromUri("rbxassetid://84849028410631") local wisp=Content.fromUri("rbxasset://textures/particles/smoke_main.dds")
 -- Authored InkSlash meshes are replayed by packAccents; no runtime mesh allocation.
 -- packAccents mirrors the original asset geometry for sequence two.



 for _,name in {"InkDroplets","InkMist"} do
  local e=Instance.new("ParticleEmitter") e.Name=name e.TextureContent=name=="InkDroplets" and blot or wisp
  e.Enabled=false e.Rate=0 e.LightEmission=0 e.LightInfluence=0
  e.Color=ColorSequence.new(INK,Color3.fromRGB(58,52,65))
  e.Lifetime=name=="InkDroplets" and NumberRange.new(.3,.65) or NumberRange.new(.4,.75)
  e.Speed=name=="InkDroplets" and NumberRange.new(12,27) or NumberRange.new(2,6)
  e.SpreadAngle=Vector2.new(65,65) e.Acceleration=Vector3.new(0,-38,0) e.Drag=1.5
  e.Rotation=NumberRange.new(-180,180) e.RotSpeed=NumberRange.new(-60,60)
  e.Size=name=="InkDroplets" and NumberSequence.new(.4,0) or NumberSequence.new({NumberSequenceKeypoint.new(0,.8),NumberSequenceKeypoint.new(.3,2),NumberSequenceKeypoint.new(1,3.5)})
  e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,name=="InkDroplets" and .1 or .5),NumberSequenceKeypoint.new(.65,.55),NumberSequenceKeypoint.new(1,1)})
  e.Parent=library
 end
 library:SetAttribute("Authoring","Authored mesh pack and existing particle textures; no editable APIs")
 library.Name="OriginalInkVFX_Runtime"
 library.Parent=script.Parent
 cache=library building=false
 return library
end
local function burst(library,folder,position,scale,count)
 local host=prepare(Instance.new("Part")) host.Name="OriginalInkParticles" host.Size=Vector3.one host.Transparency=1 host.CFrame=CFrame.new(position) host.Parent=folder
 for _,name in {"InkDroplets","InkMist"} do
  local e=library[name]:Clone() e.Parent=host
  if name=="InkDroplets" then e.Speed=NumberRange.new(12*scale,25*scale) end
  e:Emit(name=="InkDroplets" and count or math.ceil(count*.35))
 end
end
local function animateMesh(template,folder,cf,startScale,endScale,duration)
 local p=template:Clone() p.CFrame=cf p.Size=template.Size*startScale p.Parent=folder
 Tween:Create(p,TweenInfo.new(duration,Enum.EasingStyle.Quad,Enum.EasingDirection.Out),{Size=template.Size*endScale,Transparency=1}):Play()
 return p
end
-- Replay the original pack at authored size and opacity; new meshes remain separate.
local function packAccents(library,folder,stage,root,character,point,phase)
 local assets=script.Parent
 local sources={}
 if phase=="Stroke" and stage.diagonal then
  sources={} -- No spin-smear geometry on the returning cut.
  local model=assets.ReferenceRig:FindFirstChild("Model")
  local brush=model and model:FindFirstChild("5_-BrushInk_1_0_0")
  if brush then table.insert(sources,brush) end
 elseif phase=="Windup" then
  sources={assets.Smears}
  if stage.diagonal or stage.vertical then table.insert(sources,assets.StartAuraMesh) end
  local model=assets.ReferenceRig:FindFirstChild("Model")
  local brush=model and model:FindFirstChild("5_-BrushInk_1_0_0")
  if brush then table.insert(sources,brush) end
 elseif phase=="Strike" then sources={assets.InkSlash} end
 local mirrored=stage.mirror==true
 local originalRoot=assets.ReferenceRig.HumanoidRootPart.CFrame
 local function sourceFrame(cf)
  return mirrored and (originalRoot*reflectCF(originalRoot:ToObjectSpace(cf))) or cf
 end
 local delta=root.CFrame*originalRoot:Inverse()
 if stage.vertical and point and phase~="Windup" then
  local reference=assets.InkSlash:FindFirstChild("GroundEffects")
  local origin=reference and reference.Position or originalRoot.Position
  delta=(CFrame.new(point)*root.CFrame.Rotation)*(CFrame.new(origin)*originalRoot.Rotation):Inverse()
 end
 local layer=Instance.new("Folder") layer.Name="OriginalPackFullStrength" layer.Parent=folder
 local emitterCount,particleCount,meshCount=0,0,0
 local tool=character:FindFirstChild("Ink Brush")
 local liveHandle=tool and tool:FindFirstChild("Brush") and tool.Brush:FindFirstChild("Handle")
 local referenceHandle=assets.ReferenceRig:FindFirstChild("Model") and assets.ReferenceRig.Model:FindFirstChild("Handle")
 for _,source in sources do
  local followsStaff=liveHandle and referenceHandle and (source.Name=="Smears" or source.Name=="5_-BrushInk_1_0_0")
  local followFrame=followsStaff and liveHandle.CFrame or nil
  local sourceDelta=followsStaff and (followFrame*sourceFrame(referenceHandle.CFrame):Inverse()) or delta
  if source.Name=="StartAuraMesh" and stage.diagonal then
   local grip=character:FindFirstChild("InkBrushGrip",true)
   local pivot=grip and grip.Part0 and (grip.Part0.CFrame*grip.C0).Position or root.Position
   sourceDelta=CFrame.new(pivot)*root.CFrame.Rotation*CFrame.identity*originalRoot:Inverse()
  end
  local clone=source:Clone()
  if stage.diagonal and clone:IsA("Model") then
   clone:ScaleTo(clone:GetScale()*(source.Name=="InkSlash" and 1.1 or .72))
  end
  if stage.diagonal and source.Name=="InkSlash" then
   local ground=clone:FindFirstChild("GroundEffects") if ground then ground:Destroy() end
   local grip=character:FindFirstChild("InkBrushGrip",true)
   local pivot=grip and grip.Part0 and (grip.Part0.CFrame*grip.C0).Position or root.Position
   local reference=clone:FindFirstChild("Slash")
   local origin=reference and reference.Position or clone:GetPivot().Position
   local target=CFrame.new(root.Position)*root.CFrame.Rotation
   sourceDelta=target*(CFrame.new(origin)*originalRoot.Rotation):Inverse()
  end
  for _,v in clone:GetDescendants() do
   if v:IsA("BasePart") then
    v.CFrame=sourceDelta*sourceFrame(v.CFrame) v.Transparency=1
    if mirrored then mirrorGeometry(v) end
    v.Anchored=true v.CanCollide=false v.CanTouch=false v.CanQuery=false
   elseif mirrored and v:IsA("Attachment") then v.CFrame=reflectCF(v.CFrame)
   elseif v:IsA("JointInstance") or v:IsA("WeldConstraint") or v:IsA("LuaSourceContainer") then v:Destroy() end
  end
  if clone:IsA("BasePart") then clone.CFrame=sourceDelta*sourceFrame(clone.CFrame) clone.Transparency=1 if mirrored then clone=mirrorGeometry(clone) end clone.Anchored=true clone.CanCollide=false clone.CanTouch=false clone.CanQuery=false end
  clone.Parent=layer
  if followsStaff and clone:IsA("BasePart") then
   clone.Anchored=false clone.Massless=true
   local follow=Instance.new("Weld") follow.Name="InkStaffVFXFollow"
   follow.Part0=liveHandle follow.Part1=clone
   follow.C0=followFrame:ToObjectSpace(clone.CFrame) follow.Parent=clone
   clone:SetAttribute("StaffAligned",true)
  end
  if source.Name=="InkSlash" then
   local slash=clone:FindFirstChild("Slash")
   if slash and slash:IsA("BasePart") then
    local roll=stage.diagonal and 0 or (stage.vertical and math.pi*.5 or 0)
    slash.CFrame*=CFrame.Angles(0,0,roll)
   end
  end
  local objects=clone:GetDescendants() table.insert(objects,clone)
  local sparseInkCount=0 local diagonalTextures={} local diagonalEmitters=0
  for _,e in objects do
   if e:IsA("ParticleEmitter") then
    e.Enabled=false
    if mirrored then
     e.Acceleration=root.CFrame:VectorToWorldSpace(reflectVector(root.CFrame:VectorToObjectSpace(e.Acceleration)))
     e.Rotation=NumberRange.new(-e.Rotation.Max,-e.Rotation.Min)
     e.RotSpeed=NumberRange.new(-e.RotSpeed.Max,-e.RotSpeed.Min)
     if e.EmissionDirection==Enum.NormalId.Left then e.EmissionDirection=Enum.NormalId.Right elseif e.EmissionDirection==Enum.NormalId.Right then e.EmissionDirection=Enum.NormalId.Left end
    end
    local precision=stage.vertical and phase~="Windup"
    local count=math.clamp(e:GetAttribute("EmitCount") or 1,0,40)
    if precision then
     e.Rate=0
     if e.Name=="Ink" and sparseInkCount<2 then count=1 sparseInkCount+=1 else count=0 end
    end
    if stage.diagonal and not stage.horizontal then
     e.Rate=0
     local key=e.Texture
     if diagonalTextures[key] or diagonalEmitters>=12 then count=0 else
      diagonalTextures[key]=true diagonalEmitters+=1
      count=math.clamp(math.ceil(count*.35),1,4)
      e.Lifetime=NumberRange.new(math.min(e.Lifetime.Min,stage.duration*.35),math.min(e.Lifetime.Max,stage.duration*.55))
     end
    end
    emitterCount+=1 particleCount+=count
    task.delay(stage.diagonal and 0 or math.max(0,e:GetAttribute("EmitDelay") or 0),function()
     if not folder.Parent or not e.Parent then return end
     e.TimeScale=e:GetAttribute("TimeScale_Start") or 1
     e:Emit(count)
     local duration=precision and 0 or math.clamp(e:GetAttribute("EmitDuration") or 0,0,1)
     if duration>0 then
      e.Enabled=true
      task.delay(duration,function() if e.Parent then e.Enabled=false end end)
     end
    end)
   elseif e:IsA("Model") and e:FindFirstChild("Start") and e:FindFirstChild("End") then
    local first,last=e.Start,e.End
    if first:IsA("BasePart") and last:IsA("BasePart") then
     local staffStart=followsStaff and followFrame:ToObjectSpace(first.CFrame) or nil
     local staffEnd=followsStaff and followFrame:ToObjectSpace(last.CFrame) or nil
     if staffEnd then
      -- The old smear spins almost 180 degrees independently. Keep it aligned
      -- with the real shaft and let the player's animation supply the rotation.
      staffEnd=CFrame.new(staffEnd.Position)*staffStart.Rotation
     end
     local function emitMesh()
      if not folder.Parent then return end
      local p=first:Clone()
      p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false
      for _,d in p:GetDescendants() do
       if d:IsA("JointInstance") or d:IsA("WeldConstraint") or d:IsA("LuaSourceContainer") then d:Destroy() end
      end
      p.Name="OriginalPackMesh" p.Transparency=e:GetAttribute("Part_Transparency_Start") or 0 p.Parent=layer
      local range=e:GetAttribute("EffectDuration")
      local duration=stage.diagonal and math.max(.1,stage.duration*.34) or math.max(.05,typeof(range)=="NumberRange" and range.Min or .4)
      local goal={Size=last.Size,Transparency=e:GetAttribute("Part_Transparency_End") or 1}
      if followsStaff and liveHandle.Parent then
       p.Anchored=false p.Massless=true
       p.CFrame=liveHandle.CFrame*staffStart
       local follow=Instance.new("Weld") follow.Name="InkStaffVFXFollow"
       follow.Part0=liveHandle follow.Part1=p follow.C0=staffStart follow.Parent=p
       p:SetAttribute("StaffAligned",true)
       Tween:Create(follow,TweenInfo.new(duration,Enum.EasingStyle.Linear),{C0=staffEnd}):Play()
      else goal.CFrame=last.CFrame end
      Tween:Create(p,TweenInfo.new(duration,Enum.EasingStyle.Linear),goal):Play()
      local m0=p:FindFirstChildWhichIsA("SpecialMesh") local m1=last:FindFirstChildWhichIsA("SpecialMesh")
      if m0 and m1 then Tween:Create(m0,TweenInfo.new(duration),{Scale=m1.Scale,Offset=m1.Offset}):Play() end
      Debris:AddItem(p,duration+.1)
     end
     local delay=stage.diagonal and 0 or math.max(0,e:GetAttribute("EmitDelay") or 0)
     task.delay(delay,emitMesh)
     local duration=(stage.diagonal and not stage.horizontal) and 0 or math.clamp(e:GetAttribute("EmitDuration") or 0,0,1)
     local rate=math.clamp(e:GetAttribute("Rate") or 8,1,24)
     for n=1,math.min(12,math.floor(duration*rate)) do task.delay(delay+n/rate,emitMesh) end
     meshCount+=1
    end
   end
  end
 end
 folder:SetAttribute("OriginalPackEmitters",emitterCount)
 folder:SetAttribute("OriginalPackParticles",particleCount)
 folder:SetAttribute("OriginalPackMeshGroups",meshCount)
 folder:SetAttribute("HybridVFX",true)
end

local function preciseImpact(library,folder,point,root,character)
 local ray=RaycastParams.new() ray.FilterType=Enum.RaycastFilterType.Exclude ray.FilterDescendantsInstances={character,folder}
 local hit=workspace:Raycast(point+Vector3.yAxis*2,-Vector3.yAxis*5,ray)
 local normal=hit and hit.Normal or Vector3.yAxis
 local forward=root.CFrame.LookVector-normal*root.CFrame.LookVector:Dot(normal)
 if forward.Magnitude<.1 then forward=Vector3.zAxis else forward=forward.Unit end
 local origin=point+normal*.035
 local host=prepare(Instance.new("Part")) host.Name="SmallDustKick" host.Size=Vector3.one host.Transparency=1
 host.CFrame=CFrame.new(origin+normal*.1) host.Parent=folder
 local dust=Instance.new("ParticleEmitter") dust.Name="ContactDust"
 dust.Texture="rbxasset://textures/particles/smoke_main.dds"
 dust.Enabled=false dust.Rate=0 dust.Lifetime=NumberRange.new(.22,.38)
 dust.Speed=NumberRange.new(2,5) dust.Drag=5 dust.SpreadAngle=Vector2.new(65,65)
 dust.Acceleration=Vector3.new(0,-8,0) dust.LightEmission=0 dust.LightInfluence=1
 local color=hit and hit.Instance:IsA("BasePart") and hit.Instance.Color or Color3.fromRGB(125,120,115)
 dust.Color=ColorSequence.new(color)
 dust.Size=NumberSequence.new(.45,1.15)
 dust.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.6),NumberSequenceKeypoint.new(.3,.7),NumberSequenceKeypoint.new(1,1)})
 dust.Parent=host dust:Emit(5)
 folder:SetAttribute("PreciseImpact",true) folder:SetAttribute("DustParticles",5)
end

function VFX.Spawn(library,stage,root,character,point,phase)
 local folder=Instance.new("Folder") folder.Name="InkM1FX" folder:SetAttribute("OriginalVFX",true) folder:SetAttribute("Variant",stage.name)
 folder.Parent=workspace
 local cf=root.CFrame
 if phase=="Windup" then
  local tool=character:FindFirstChild("Ink Brush")
  local tip=tool and tool:FindFirstChild("Brush") and tool.Brush:FindFirstChild("5_-BrushInk_1_0_0")
  burst(library,folder,tip and tip.Position or (root.Position+Vector3.yAxis),.35,5)
 elseif stage.vertical then
  point=point or (root.Position+cf.LookVector*4-Vector3.yAxis*3)
  preciseImpact(library,folder,point,root,character)
  -- Keep the original impact accents, without the procedural puddle/blob.
  burst(library,folder,point+Vector3.yAxis*.3,.5,7)
 elseif stage.diagonal then
  -- Use the original large slash; omit the extra procedural crescent and rim.
  -- The curved ribbon follows the real tip through the rising diagonal.
  -- Avoid layering the old horizontal backhand crescent over that path.
  local tool=character:FindFirstChild("Ink Brush")
  local handle=tool and tool:FindFirstChild("Brush") and tool.Brush:FindFirstChild("Handle")
  if handle then burst(library,folder,handle.CFrame:PointToWorldSpace(Vector3.new(0,0,5.5)),.45,5) end
 else
  local reverse=stage.mirror==true
  local localBase=CFrame.new(0,.6,-1.5)*CFrame.Angles(math.rad(12),0,math.rad(9))
  local base=cf*(reverse and reflectCF(localBase) or localBase)
  local ribbon=(reverse and library:FindFirstChild("MirroredSweepCrescent")) or library:FindFirstChild("SweepCrescent")
  local edge=(reverse and library:FindFirstChild("MirroredSweepDryEdge")) or library:FindFirstChild("SweepDryEdge")
  if ribbon then animateMesh(ribbon,folder,base,.82,1.12,.32) end
  if edge then animateMesh(edge,folder,base,.82,1.12,.26) end
  burst(library,folder,root.Position+cf.LookVector*4+Vector3.yAxis*.7,.45,5)
 end
 packAccents(library,folder,stage,root,character,point,phase)
 Debris:AddItem(folder,4.5)
 return folder
end
return VFX