-- Both spine deformation and character motion are baked from the Blender scene.
local Assets=script.Parent
local Playback=require(Assets:WaitForChild('InkDragonBlenderPlayback'))
local Ink=require(Assets:WaitForChild('InkDragonInkFX'))
local Burst=require(Assets:WaitForChild('InkDragonBurstFX'))
local Timeline=require(Assets:WaitForChild('InkDragonTimeline'))
local VFX={}
local function ease(x)x=math.clamp(x,0,1)return x*x*(3-2*x)end
function VFX.New(parent,origin,_,impactWorld)
 impactWorld=impactWorld or Timeline.ResolveImpact(origin,{parent})
 local impact=origin:PointToObjectSpace(impactWorld)
 local correction
 local model=Assets:WaitForChild('InkDragonVolume'):Clone()
 model.Name='VolumeInkDragon' model:PivotTo(origin)
 local refs={} for _,v in model.ReferencePoints:GetChildren() do refs[v.Name]=v.Value end
 local scale=refs.flow_00.Y/8
 correction=impact-Vector3.new(0,-2.65,-12.8)*scale
 local order,info,parts={},{},{}
 local function visit(o)
  if o:IsA('Bone') then table.insert(order,o) info[o]=origin:ToObjectSpace(o.WorldCFrame)
  elseif o:IsA('BasePart') then
   o.Anchored=true o.CanCollide=false o.CanTouch=false o.CanQuery=false o.CastShadow=false
   table.insert(parts,{p=o,alpha=o.Transparency}) o.Transparency=1
  end
  for _,c in o:GetChildren() do visit(c) end
 end
 visit(model) model.Parent=parent
 local bodyLength=0 for i=0,30 do bodyLength+=(refs[string.format('flow_%02d',i+1)]-refs[string.format('flow_%02d',i)]).Magnitude end
 local accents=Ink.New(model,origin,.85,impactWorld) local burst=Burst.New(model,origin,impactWorld)
 local self={model=model,focus=origin,parts=parts}
 function self:Record()end
 function self:Update(t,tip)
  local pose=Playback.Sample(t) local visibility=1-ease((t-5.45)/.35)
  for _,p in parts do p.p.Transparency=1-(1-p.alpha)*visibility end
  -- Blender native units are scaled to the runtime template's reference skeleton.
  local shift=correction*ease((t-3.25)/1.15)
  local function deform(n)
   local m=pose.dragon[n] or CFrame.identity
   return CFrame.new(m.Position*scale+shift)*m.Rotation
  end
  local desired={}
  for _,b in order do
   local target=origin*deform(b.Name)*info[b]
   local parentFrame=desired[b.Parent] or b.Parent.CFrame
   b.Transform=(parentFrame*b.CFrame):ToObjectSpace(target) desired[b]=target
  end
  local hd=deform('head') local neck=hd:PointToWorldSpace(refs.flow_00)
  local forward=hd:VectorToWorldSpace(-Vector3.xAxis)
  local snout=neck+forward*(2.6*scale)
  self.focus=origin*CFrame.lookAt(snout,snout+forward)
  local function at(distance)
   local f=math.clamp(distance/bodyLength*31,0,30.999) local i=math.floor(f) local u=f-i
   local n0,n1=string.format('flow_%02d',i),string.format('flow_%02d',i+1)
   local a=deform(n0):PointToWorldSpace(refs[n0]);local b=deform(n1):PointToWorldSpace(refs[n1])
   local tangent=a-b if tangent.Magnitude<.001 then tangent=-forward end
   return a:Lerp(b,u),tangent
  end
  accents:Update(t,visibility,at,CFrame.lookAt(neck,neck+forward),tip)
  burst:Update(t,self.focus)
 end
 function self:DragonFocus()return self.focus end
 function self:Destroy()model:Destroy()end
 self:Update(0) return self
end
return VFX



