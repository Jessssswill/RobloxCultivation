local Run = game:GetService("RunService")
local Motion = {}
Motion.__index = Motion
local library = script.Parent:WaitForChild("ComboAnimations")
local aliases = {Torso="UpperTorso",Pelvis="LowerTorso",["Left Arm"]="LeftUpperArm",["Right Arm"]="RightUpperArm",["Left Leg"]="LeftUpperLeg",["Right Leg"]="RightUpperLeg",["Left Elbow"]="LeftLowerArm",["Right Elbow"]="RightLowerArm",["Left Wrist"]="LeftHand",["Right Wrist"]="RightHand",["Left Knee"]="LeftLowerLeg",["Right Knee"]="RightLowerLeg",["Left Ankle"]="LeftFoot",["Right Ankle"]="RightFoot",Handle="BrushHandle"}
local function readClip(folder)
 local clip=folder:FindFirstChildWhichIsA("KeyframeSequence")
 local frames=clip:GetKeyframes()
 table.sort(frames,function(a,b)return a.Time<b.Time end)
 local data={frames={},length=frames[#frames].Time,folder=folder}
 for _,frame in frames do
  local poses={}
  for _,p in frame:GetDescendants() do if p:IsA("Pose") then poses[p.Name]=p.CFrame end end
  table.insert(data.frames,{time=frame.Time,poses=poses})
 end
 return data
end
function Motion.New(character,root,tool)
 local self=setmetatable({character=character,root=root,tool=tool,clips={}},Motion)
 for i=1,3 do self.clips[i]=readClip(library:WaitForChild(tostring(i))) end
 return self
end
function Motion:Sample(hit,name,progress)
 local clip=self.clips[hit]
 local time=math.clamp(progress,0,1)*clip.length
 name=aliases[name] or name
 local a,b=clip.frames[1],clip.frames[#clip.frames]
 for i=2,#clip.frames do if time<=clip.frames[i].time then a,b=clip.frames[i-1],clip.frames[i] break end end
 local alpha=math.clamp((time-a.time)/math.max(.00001,b.time-a.time),0,1)
 return (a.poses[name] or CFrame.identity):Lerp(b.poses[name] or CFrame.identity,alpha)
end
function Motion:Begin(hit)
 self:Finish()
 self.hit=hit
 local folder=self.clips[hit].folder
 local grip=self.character:FindFirstChild("InkBrushGrip",true)
 local hand=self.character:FindFirstChild(folder:GetAttribute("Hand"))
 if grip and hand then
  grip.Part0=hand grip.Parent=hand
  grip.C0=folder:GetAttribute("GripC0") grip.C1=folder:GetAttribute("GripC1")
 end
 if hit==3 then
  self.baseY=self.root.Position.Y self.lastLift=0
  self.humanoid=self.character:FindFirstChildOfClass("Humanoid")
  self.autoRotate=self.humanoid.AutoRotate self.humanoid.AutoRotate=false
  self.attachment=Instance.new("Attachment") self.attachment.Name="InkComboJumpAttachment" self.attachment.Parent=self.root
  self.force=Instance.new("VectorForce") self.force.Name="InkComboJumpGravity"
  self.force.Attachment0=self.attachment self.force.ApplyAtCenterOfMass=true
  self.force.RelativeTo=Enum.ActuatorRelativeTo.World
  self.force.Parent=self.root
 end
end
function Motion:StepRoot(progress)
 if self.hit~=3 or not self.root.Parent then return end
 local pose=self:Sample(3,"LowerTorso",progress)
 local lift=math.max(0,pose.Y)
 self.force.Force=Vector3.yAxis*self.root.AssemblyMass*workspace.Gravity
 if lift>0 or self.lastLift>0 then
  self.humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
  self.root.CFrame=self.root.CFrame+Vector3.yAxis*(self.baseY+lift-self.root.Position.Y)
  local v=self.root.AssemblyLinearVelocity self.root.AssemblyLinearVelocity=Vector3.new(v.X,0,v.Z)
 end
 self.lastLift=lift
 self.tool:SetAttribute("SlamPhase",progress<.15 and "Windup" or (progress<.4 and "AirborneSpin" or (progress<.52 and "Downstroke" or "Recovery")))
end
function Motion:Pose(hit,name,progress)
 local pose=self:Sample(hit,name,progress)
 if hit==3 and name=="Pelvis" then pose=pose-Vector3.yAxis*math.max(0,pose.Y) end
 return pose
end
function Motion:Finish()
 if self.force then self.force:Destroy() self.force=nil end
 if self.attachment then self.attachment:Destroy() self.attachment=nil end
 if self.humanoid and self.humanoid.Parent and self.autoRotate~=nil then self.humanoid.AutoRotate=self.autoRotate end
 self.autoRotate=nil self.hit=nil
end
function Motion:Destroy() self:Finish() end
return Motion