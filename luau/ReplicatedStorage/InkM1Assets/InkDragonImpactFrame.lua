-- One frozen live-pose silhouette, then its inverse. No blank-screen flash.
local Impact={}
local function make(class,props,parent)
 local o=Instance.new(class) for k,v in props do o[k]=v end o.Parent=parent return o
end
function Impact.New(gui,character,dragon,camera,impactPoint)
 local frame=make("ViewportFrame",{Name="MonochromeImpact",Size=UDim2.fromScale(1,1),BackgroundColor3=Color3.new(0,0,0),BorderSizePixel=0,Ambient=Color3.new(1,1,1),LightColor=Color3.new(1,1,1),LightDirection=Vector3.new(0,-1,-1),ZIndex=20},gui)
 local world=Instance.new("WorldModel") world.Parent=frame
 local cam=Instance.new("Camera") cam.CFrame=camera.CFrame cam.FieldOfView=camera.FieldOfView cam.Parent=frame frame.CurrentCamera=cam
 local parts={}
 local function snapshot(source)
  local container=Instance.new("Model") container.Name=source.Name.."Silhouette" container.Parent=world
  for _,original in source:GetDescendants() do if original:IsA("BasePart") and original.Transparency<.95 then
   local was=original.Archivable original.Archivable=true local p=original:Clone() original.Archivable=was
   -- Copy Transform explicitly: it is not retained by Clone for skinned mesh bones.
   local transforms={}
   local function remember(o,path)
    for _,child in o:GetChildren() do
     local nextPath=path.."/"..child.Name
     if child:IsA("Bone") then transforms[nextPath]=child.Transform end
     remember(child,nextPath)
    end
   end
   remember(original,"")
   for _,o in p:GetDescendants() do
    if not o:IsA("Bone") and not o:IsA("SpecialMesh") then o:Destroy()
    elseif o:IsA("SpecialMesh") then o.TextureId="" o.VertexColor=Vector3.one end
   end
   p.Anchored=true p.CanCollide=false p.CanQuery=false p.CanTouch=false p.CastShadow=false p.LocalTransparencyModifier=0
   p.CFrame=original.CFrame p.Transparency=0 p.Color=Color3.new(1,1,1) p.Material=Enum.Material.Neon
   if p:IsA("MeshPart") then p.TextureID="" end
   p.Parent=container table.insert(parts,p)
   local function apply(o,path)
    for _,child in o:GetChildren() do
     local nextPath=path.."/"..child.Name
     if child:IsA("Bone") and transforms[nextPath] then child.Transform=transforms[nextPath] end
     apply(child,nextPath)
    end
   end
   apply(p,"")
  end end
 end
 snapshot(character) snapshot(dragon)
 -- A frozen ink splash gives the contact point a strong readable silhouette.
 local rng=Random.new(83)
 for i=1,15 do
  local a=i/15*math.pi*2 local length=rng:NextNumber(3,10)
  local direction=Vector3.new(math.cos(a),rng:NextNumber(.05,.6),math.sin(a)).Unit
  local p=make("Part",{Name="WhiteImpactStroke",Shape=Enum.PartType.Ball,Size=Vector3.new(rng:NextNumber(.15,.55),rng:NextNumber(.12,.35),length),Anchored=true,CanCollide=false,Color=Color3.new(1,1,1),Material=Enum.Material.Neon,CFrame=CFrame.lookAt(impactPoint+direction*length*.5,impactPoint+direction*length)},world)
  table.insert(parts,p)
 end
 local screen=camera:WorldToViewportPoint(impactPoint)
 local height=camera.ViewportSize.Y
 local center=Vector2.new(screen.X/math.max(1,camera.ViewportSize.X),screen.Y/math.max(1,height))
 center=Vector2.new(math.clamp(center.X,.2,.8),math.clamp(center.Y,.2,.8))
 local rays={}
 local overlay=make("Frame",{Name="ImpactSpeedLines",Size=UDim2.fromScale(1,1),BackgroundTransparency=1,ZIndex=21},gui)
 for i=1,24 do
  local angle=i/24*math.pi*2 local distance=rng:NextNumber(.16,.36) local length=rng:NextNumber(.10,.30)
  rays[i]=make("Frame",{AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(center.X+math.cos(angle)*(distance+length*.5),center.Y+math.sin(angle)*(distance+length*.5)),Size=UDim2.new(length,0,0,i%4==0 and 4 or 2),Rotation=math.deg(angle),BackgroundColor3=Color3.new(1,1,1),BorderSizePixel=0,ZIndex=21},overlay)
 end
 local renderedFrames=0
 return {Update=function(_,age)
  renderedFrames+=1
  local inverse=age>=.033 local color=inverse and Color3.new(0,0,0) or Color3.new(1,1,1)
  frame.BackgroundColor3=inverse and Color3.new(1,1,1) or Color3.new(0,0,0)
  for _,p in parts do p.Color=color end
  for _,r in rays do r.BackgroundColor3=color end
  local visible=age>=0 and (age<.06 or renderedFrames<=2) frame.Visible=visible overlay.Visible=visible
 end,Destroy=function()frame:Destroy() overlay:Destroy()end}
end
return Impact



