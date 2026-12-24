local Motion={}
local assets=script.Parent
local function ease(x) x=math.clamp(x,0,1) return x*x*(3-2*x) end
local Choreography=require(assets:WaitForChild("InkDragonChoreography"))
function Motion.Poses(t) return Choreography.Sample(t) end
function Motion.Bind(rig,tool,manual)
 local self={rig=rig,tool=tool,manual=manual,joints={},saved={},followers={},kinematic={}}
 local root=rig:FindFirstChild("HumanoidRootPart") assert(root,"Ink Dance requires a root") self.root=root
 local grip=rig:FindFirstChild("InkBrushGrip",true) assert(grip and grip.Part1,"Ink Dance requires an equipped brush")
 self.grip=grip self.gripSaved={Part0=grip.Part0,Parent=grip.Parent,C0=grip.C0,C1=grip.C1,Transform=grip.Transform}
 grip.Part0=rig.RightHand grip.Parent=rig.RightHand
 grip.C0=CFrame.new(0,-.10804,0)*CFrame.Angles(0,math.pi,0) grip.C1=CFrame.new(0,0,-.8)
 for _,j in rig:GetDescendants() do
  if (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) and j.Part0 and j.Part1 then table.insert(self.joints,j) self.saved[j]=j.Transform
   if j:IsA("AnimationConstraint") then self.kinematic[j]=j.IsKinematic j.IsKinematic=true end
  end
  if manual and (j:IsA("Weld") or j:IsA("WeldConstraint")) and j.Part0 and j.Part1 then
   table.insert(self.followers,{a=j.Part0,b=j.Part1,offset=j.Part0.CFrame:ToObjectSpace(j.Part1.CFrame)})
  end
 end
 function self:Update(t)
  local poses,spin,desiredDirection=Motion.Poses(t)
  local worlds={[root]=root.CFrame}
  local transforms={}
  for _,j in self.joints do
   local name=j==grip and "BrushHandle" or j.Part1.Name
   local pose=poses[name] or CFrame.identity
   if name=="LowerTorso" then pose=CFrame.new(pose.X,pose.Y,0)*pose.Rotation end
   if j~=grip and name~="LowerTorso" then pose=pose.Rotation end
   local weight=ease((5.8-t)/.28)
   transforms[j]=(self.saved[j] or CFrame.identity):Lerp(pose,weight)
  end
  for pass=1,18 do for _,j in self.joints do if j~=grip and worlds[j.Part0] then worlds[j.Part1]=worlds[j.Part0]*j.C0*transforms[j]*j.C1:Inverse() end end end
  local hand=worlds[grip.Part0]
  if hand then
   local direction=desiredDirection
   local dir=root.CFrame:VectorToWorldSpace(direction.Unit)
   local base=hand*grip.C0
   local rotation=CFrame.lookAt(Vector3.zero,-dir,Vector3.yAxis).Rotation
   local target=base.Rotation:Inverse()*rotation
   local weight=ease((5.8-t)/.28)
   transforms[grip]=(self.saved[grip] or CFrame.identity):Lerp(target,weight)
   worlds[grip.Part1]=base*transforms[grip]*grip.C1:Inverse()
  end
  for _,j in self.joints do if j.Parent then j.Transform=transforms[j] end end
  if manual then
   for p,cf in worlds do if p.Parent then p.CFrame=cf end end
   for pass=1,3 do for _,f in self.followers do if f.a.Parent and f.b.Parent then f.b.CFrame=f.a.CFrame*f.offset end end end
  end
  local h=worlds[grip.Part1] or grip.Part1.CFrame
  return h:PointToWorldSpace(Vector3.new(0,0,5.5)),spin,hand and (hand*grip.C0).Position or h.Position
 end
 function self:Destroy()
  for j,cf in self.saved do if j.Parent then j.Transform=cf end end
  for j,wasKinematic in self.kinematic do if j.Parent then j.IsKinematic=wasKinematic end end
  if grip.Parent and self.gripSaved.Part0.Parent then
   grip.Part0=self.gripSaved.Part0 grip.C0=self.gripSaved.C0 grip.C1=self.gripSaved.C1 grip.Parent=self.gripSaved.Parent grip.Transform=self.gripSaved.Transform
  end
 end
 return self
end
return Motion

