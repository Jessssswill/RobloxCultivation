-- Other clients see the same combo poses and authored ink meshes.
local Players=game:GetService('Players') local Run=game:GetService('RunService')
local a=game.ReplicatedStorage:WaitForChild('InkM1Assets')
local Motion=require(a.InkComboMotion) local VFX=require(a.OriginalInkVFX)
local remote=game.ReplicatedStorage:WaitForChild('InkM1Remote')
local active={};local library
local duration={.9346,.9346,1.95}
local stages={{yaw=-14,scale=.8,contact=.57},{yaw=14,scale=.8,contact=.57,horizontal=true,mirror=true},{yaw=0,scale=1.15,contact=.495726469,vertical=true}}
local function finish(p)
 local s=active[p] if not s then return end active[p]=nil
 if s.conn then s.conn:Disconnect() end
 for j,v in s.saved do if j.Parent then j.Transform=v.transform if j:IsA('AnimationConstraint') then j.IsKinematic=v.kinematic end end end
end
remote.OnClientEvent:Connect(function(action,p,index,start)
 if action=='ResetCombo' then return end
 if action~='Begin' or p==Players.LocalPlayer then return end
 finish(p)
 local c=p.Character local root=c and c:FindFirstChild('HumanoidRootPart') local tool=c and c:FindFirstChild('Ink Brush')
 if not root or not tool then return end
 local motion=Motion.New(c,root,tool);local s={saved={},windup=false,strike=false};active[p]=s
 for _,j in c:GetDescendants() do if (j:IsA('Motor6D') or j:IsA('AnimationConstraint')) and j.Part0 and j.Part1 then
  s.saved[j]={transform=j.Transform,kinematic=j:IsA('AnimationConstraint') and j.IsKinematic or false}if j:IsA('AnimationConstraint') then j.IsKinematic=true end
 end end
 if not library then local ok,v=pcall(VFX.Build) if ok then library=v end end
 local stage=table.clone(stages[index]);stage.duration=duration[index]
 s.conn=Run.PreSimulation:Connect(function()
  if not tool.Parent or tool.Parent~=c or not c.Parent then finish(p)return end
  local progress=(workspace:GetServerTimeNow()-start)/duration[index]
  if progress>=1 then finish(p)return end
  for j in s.saved do if j.Parent then
   local pose=motion:Sample(index,j.Part1.Name,progress)
   if index==3 and j.Part1.Name=='LowerTorso' then pose-=Vector3.yAxis*math.max(0,pose.Y) end
   j.Transform=pose
  end end
  if library and not s.windup and progress>.04 then s.windup=true VFX.Spawn(library,stage,root,c,nil,'Windup') end
  if library and not s.strike and progress>=stage.contact then s.strike=true VFX.Spawn(library,stage,root,c,nil,'Strike') end
 end)
end)
Players.PlayerRemoving:Connect(finish)

