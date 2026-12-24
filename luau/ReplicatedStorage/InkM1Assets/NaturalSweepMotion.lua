local Sweep={}
local function ease(t) t=math.clamp(t,0,1) return t*t*(3-2*t) end
function Sweep.New(character,root,tool)
 local shoulder=character:FindFirstChild("RightShoulder",true)
 local elbow=character:FindFirstChild("RightElbow",true)
 local wrist=character:FindFirstChild("RightWrist",true)
 if not shoulder or not elbow or not wrist then return nil end
 local target=Instance.new("Attachment",root) target.Name="InkSweepHandTarget"
 local self={} local active=false local initialHand local initialBrush
 local length1=(elbow.C0.Position-shoulder.C1.Position).Magnitude
 local length2=(wrist.C0.Position-elbow.C1.Position).Magnitude
 local function limbRotation(up,right)
  right=right-up*right:Dot(up)
  if right.Magnitude<.01 then right=root.CFrame.RightVector-up*root.CFrame.RightVector:Dot(up) end
  right=right.Unit
  return CFrame.fromMatrix(Vector3.zero,right,up,right:Cross(up))
 end
 function self:Start()
  initialHand=root.CFrame:PointToObjectSpace(wrist.Part1.Position)
  initialBrush=root.CFrame:VectorToObjectSpace(tool.Brush.Handle.CFrame.ZVector)
  active=true
 end
 function self:Update(p)
  if not active then return end
  local lift=ease(p/.25) local cut=ease((p-.31)/.34) local follow=ease((p-.65)/.16)
  local chamber=Vector3.new(1.25,.95,.18) local contact=Vector3.new(.15,.55,-.8) local finish=Vector3.new(-.25,.65,-.6)
  local hand=initialHand:Lerp(chamber,lift)
  if p>.31 then hand=chamber:Lerp(contact,cut) end
  if p>.65 then hand=contact:Lerp(finish,follow) end
  local angle=math.rad(103-168*cut-6*follow)
  local dir=initialBrush:Lerp(Vector3.new(math.sin(angle),.1,-math.cos(angle)).Unit,lift).Unit
  local worldDir=root.CFrame:VectorToWorldSpace(dir)
  local brushRotation=CFrame.lookAt(Vector3.zero,-worldDir,root.CFrame.UpVector).Rotation
  local grip=character:FindFirstChild("InkBrushGrip",true) if not grip then return end
  local handRotation=brushRotation*grip.C1.Rotation*grip.C0.Rotation:Inverse()
  local desired=CFrame.new(root.CFrame:PointToWorldSpace(hand))*handRotation
  local start=(shoulder.Part0.CFrame*shoulder.C0).Position
  local goal=(desired*wrist.C1).Position
  local offset=goal-start local distance=math.clamp(offset.Magnitude,.08,length1+length2-.015)
  local direction=offset.Unit
  local endpoint=start+direction*distance
  local pole=root.CFrame:PointToWorldSpace(Vector3.new(3,.6,.3))-start
  local bend=pole-direction*pole:Dot(direction) bend=bend.Unit
  local along=(length1*length1-length2*length2+distance*distance)/(2*distance)
  local height=math.sqrt(math.max(0,length1*length1-along*along))
  local middle=start+direction*along+bend*height
  local normal=direction:Cross(bend).Unit
  local upperR=limbRotation((start-middle).Unit,normal)
  local lowerR=limbRotation((middle-endpoint).Unit,normal)
  local upper=CFrame.new(start)*upperR*CFrame.new(-shoulder.C1.Position)
  local lower=CFrame.new(middle)*lowerR*CFrame.new(-elbow.C1.Position)
  local palm=CFrame.new(endpoint)*handRotation*CFrame.new(-wrist.C1.Position)
  target.CFrame=root.CFrame:ToObjectSpace(palm)
  local weight=math.min(ease(p/.14),1-ease((p-.81)/.19))
  local upperPose=shoulder.C0:Inverse()*shoulder.Part0.CFrame:Inverse()*upper*shoulder.C1
  local lowerPose=elbow.C0:Inverse()*upper:Inverse()*lower*elbow.C1
  local wristPose=wrist.C0:Inverse()*lower:Inverse()*palm*wrist.C1
  shoulder.Transform=shoulder.Transform:Lerp(upperPose,weight)
  elbow.Transform=elbow.Transform:Lerp(lowerPose,weight)
  wrist.Transform=wrist.Transform:Lerp(wristPose,weight)
  tool:SetAttribute("SweepPhase",p<.31 and "Windup" or (p<.65 and "Cut" or (p<.81 and "FollowThrough" or "Recovery")))
 end
 function self:Stop() active=false end
 function self:Destroy() target:Destroy() end
 return self
end
return Sweep