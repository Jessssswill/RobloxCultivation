local tool=script.Parent
local Players=game:GetService("Players")
local Run=game:GetService("RunService")
local Tween=game:GetService("TweenService")
local Debris=game:GetService("Debris")
local player=Players.LocalPlayer
local assets=game.ReplicatedStorage:WaitForChild("InkM1Assets")
local Rules=require(assets:WaitForChild("InkQiRules"))
local OriginalVFX=require(assets:WaitForChild("OriginalInkVFX"))
local CurvedRibbon=require(assets:WaitForChild("CurvedInkRibbon"))
local ribbonRenderer
local NaturalSweep=require(assets:WaitForChild("NaturalSweepMotion"))
local naturalSweep
local ComboMotion=require(assets:WaitForChild("InkComboMotion"))
local comboMotion
local originalLibrary
local ready=false
local equipped=false local busy=false local queued=false local combo=0 local lastEnd=-10 local serial=0
local char,hum,root,tracks,driver,gui,label
local restDriver,brushTrail,brushTrailAttachments,supportIK,supportTarget
local previewGravity,previewGravityAttachment
local previousWalk,previousJump,previousAutoRotate
local liveEffects={}
local stages={
 {name="Ink Sweep",duration=.9346,yaw=-14,scale=.8,contact=.57},
 {name="Reverse Backhand",duration=.9346,yaw=14,scale=.8,contact=.57,horizontal=true,mirror=true},
 {name="Jump Slam",duration=1.950000048,yaw=0,scale=1.15,contact=0.495726469,vertical=true}
}
-- Independently authored joint poses: backhand and overhead slam.
-- Each row is normalized time followed by rotations in degrees.
local poses={
 [2]={
 ["Right Arm"]={{0,20,0,12},{.24,65,-20,20},{.5,78,0,4},{.7,82,22,-20},{1,20,0,12}},
 ["Left Arm"]={{0,14,0,-12},{.25,22,10,-22},{.58,-16,-10,-25},{.78,-10,-8,-18},{1,14,0,-12}},
 Torso={{0,0,0,0},{.25,4,-24,-3},{.34,3,-23,-3},{.62,-8,30,4},{.78,-5,27,3},{1,0,0,0}},
 Head={{0,0,0,0},{.3,0,12,0},{.65,-3,-14,0},{1,0,0,0}},
 ["Right Leg"]={{0,0,0,0},{.28,5,10,4},{.65,12,-10,5},{1,0,0,0}},
 ["Left Leg"]={{0,0,0,0},{.28,-6,10,-4},{.65,-4,-10,-5},{1,0,0,0}},
 ["Right Elbow"]={{0,-28,0,0},{.3,-58,0,0},{.65,-32,0,0},{1,-28,0,0}},
 ["Left Elbow"]={{0,-22,0,0},{.3,-35,0,0},{.68,-28,0,0},{1,-22,0,0}},
 Handle={{0,0,0,0},{1,0,0,0}},
 },
 [3]={
  ["Right Arm"]={{0,22,-8,12},{.2,108,8,15},{.39,152,6,12},{.5,148,4,10},{.68,82,-6,8},{.78,74,-10,10},{.9,48,-4,10},{1,20,0,12}},
  ["Left Arm"]={{0,14,5,-12},{.18,24,-18,-32},{.38,38,-30,-52},{.51,24,-25,-48},{.68,-24,-18,-32},{.78,-30,-12,-26},{.9,-10,-5,-18},{1,12,0,-10}},
  Torso={{0,0,0,0},{.2,8,-8,2},{.4,15,-12,3},{.5,4,-8,1},{.67,-37,12,-5},{.77,-43,14,-5},{.87,-30,10,-3},{1,0,0,0}},
  Head={{0,0,0,0},{.4,8,6,0},{.68,-12,-7,0},{.8,-8,-6,0},{1,0,0,0}},
  ["Right Leg"]={{0,0,0,0},{.3,32,5,7},{.49,38,5,8},{.68,42,-5,8},{.79,36,-5,8},{1,0,0,0}},
  ["Left Leg"]={{0,0,0,0},{.3,-16,-5,-8},{.49,-22,-5,-8},{.68,-24,6,-8},{.79,-18,6,-7},{1,0,0,0}},
  Handle={{0,0,0,0},{1,0,0,0}},
  ["Right Elbow"]={{0,-28,0,0},{.25,-58,0,0},{.4,-70,0,0},{.52,-48,0,0},{.68,-10,0,0},{.79,-12,0,0},{1,-28,0,0}},
  ["Left Elbow"]={{0,-22,0,0},{.22,-38,0,0},{.42,-48,0,0},{.54,-34,0,0},{.7,-22,0,0},{.83,-28,0,0},{1,-22,0,0}},

 }
}
local function supportPose(hit,name,time)
 local pulse=math.sin(math.clamp(time,0,1)*math.pi)
 local landing=hit==3 and math.exp(-((time-.72)/.14)^2) or 0
 local crouch=hit==3 and (pulse*.6+landing*.4) or pulse*.25
 if name=="Pelvis" then
  local drop=hit==3 and (.12*pulse+.22*landing) or .28*crouch
  return CFrame.new(0,-drop,hit==3 and -.18*landing or 0)*CFrame.Angles(0,0,math.rad((hit==2 and -3 or 3)*pulse))
 end
 if name:find("Knee") then return CFrame.Angles(math.rad((hit==3 and 32 or 16)*crouch),0,0) end
 if name:find("Ankle") then return CFrame.Angles(math.rad(-(hit==3 and 16 or 9)*crouch),0,0) end
 if name:find("Wrist") then return CFrame.Angles(math.rad(-12*pulse),math.rad((hit==2 and -8 or 6)*pulse),math.rad((hit==2 and -18 or 10)*pulse)) end
 if name:find("Elbow") then return CFrame.Angles(math.rad(-28*pulse),0,0) end
 return CFrame.identity
end
local function authoredPose(hit,name,time)
 -- The backhand is led by the right arm; mirror the authored left-arm path.
 local mirrored=false
 local keys=poses[hit] and poses[hit][name]
 if not keys then return supportPose(hit,name,time) end
 local index=#keys-1
 for n=1,#keys-1 do if time<=keys[n+1][1] then index=n break end end
 local a,b=keys[index],keys[index+1]
 local before=keys[math.max(1,index-1)] local after=keys[math.min(#keys,index+2)]
 local span=math.max(.001,b[1]-a[1])
 local t=math.clamp((time-a[1])/span,0,1)
 local angles={}
 -- Cubic Hermite interpolation carries velocity through neighboring poses.
 for channel=2,4 do
  local m0=index==1 and 0 or (b[channel]-before[channel])/math.max(.001,b[1]-before[1])*span
  local m1=index+1==#keys and 0 or (after[channel]-a[channel])/math.max(.001,after[1]-a[1])*span
  angles[channel]=(2*t^3-3*t^2+1)*a[channel]+(t^3-2*t^2+t)*m0+(-2*t^3+3*t^2)*b[channel]+(t^3-t^2)*m1
 end
 local result=CFrame.Angles(math.rad(angles[2]),math.rad(angles[3]),math.rad(angles[4]))
 if mirrored then local x,y,z=result:ToOrientation() result=CFrame.Angles(x,-y,-z) end
 return result
end
local function text(s) if label then label.Text=s end end
local gripTween
local function switchHand(side,style,speed)
 local index=style=="Slam" and 3 or (side=="Right" and 2 or 1)
 local data=assets.ComboAnimations:FindFirstChild(tostring(index))
 local grip=char and char:FindFirstChild("InkBrushGrip",true)
 local hand=char and data and char:FindFirstChild(data:GetAttribute("Hand"))
 if grip and hand then
  grip.Part0=hand grip.Parent=hand
  grip.C0=data:GetAttribute("GripC0") grip.C1=data:GetAttribute("GripC1")
 end
 tool:SetAttribute("GripPosition",index==3 and "Lower shaft" or "Original sweep grip")
 tool.ChangeBrushHand:FireServer(side,"Combo"..index,speed)
end
local function clearPreviewGravity()
 if previewGravity then previewGravity:Destroy() previewGravity=nil end
 if previewGravityAttachment then previewGravityAttachment:Destroy() previewGravityAttachment=nil end
end
local function cleanup()
 ready=false
 tool:SetAttribute("M1Ready",false)
 if comboMotion then comboMotion:Destroy() comboMotion=nil end
 if naturalSweep then naturalSweep:Destroy() naturalSweep=nil end
 clearPreviewGravity()
 if ribbonRenderer then ribbonRenderer:Destroy() ribbonRenderer=nil end
 serial+=1 busy=false queued=false combo=0
 if equipped and char and tool.Parent==char then switchHand("Left") end
 if driver then driver:Disconnect() driver=nil end
 if restDriver then restDriver:Disconnect() restDriver=nil end
 if supportIK then supportIK:Destroy() supportIK=nil end
 if supportTarget then supportTarget:Destroy() supportTarget=nil end
 if brushTrail then brushTrail:Destroy() brushTrail=nil end
 if brushTrailAttachments then for _,a in brushTrailAttachments do a:Destroy() end brushTrailAttachments=nil end
 if tracks then for _,t in tracks do if t.joint.Parent then t.joint.Transform=t.original end end end
 if hum and hum.Parent and previousWalk then hum.WalkSpeed=previousWalk hum.JumpPower=previousJump end
 if hum and hum.Parent and previousAutoRotate~=nil then hum.AutoRotate=previousAutoRotate end
 previousAutoRotate=nil
 previousWalk=nil
 for _,f in liveEffects do if f.Parent then f:Destroy() end end liveEffects={}
 if gui then gui:Destroy() gui=nil label=nil end
 tool:SetAttribute("Attacking",false) tool:SetAttribute("Combo",0)
end
local function gather()
 tracks={}
 local sourceRig=assets.ReferenceRig
 for _,track in assets.Timeline["1"].Rig:GetChildren() do
  local hierarchy=track:FindFirstChild("_hier")
  if hierarchy then
   local pieces=string.split(hierarchy.Value,".") local name=pieces[#pieces]
   local sourceJoint
   for _,j in sourceRig:GetDescendants() do if j:IsA("Motor6D") and j.Part1 and j.Part1.Name==name then sourceJoint=j break end end
   local mapping={Head="Neck",Torso=hum.RigType==Enum.HumanoidRigType.R15 and "Waist" or "RootJoint",["Left Arm"]=hum.RigType==Enum.HumanoidRigType.R15 and "LeftShoulder" or "Left Shoulder",["Right Arm"]=hum.RigType==Enum.HumanoidRigType.R15 and "RightShoulder" or "Right Shoulder",["Left Leg"]=hum.RigType==Enum.HumanoidRigType.R15 and "LeftHip" or "Left Hip",["Right Leg"]=hum.RigType==Enum.HumanoidRigType.R15 and "RightHip" or "Right Hip",Handle="InkBrushGrip"}
   local targetName=mapping[name] local target
   for _,j in char:GetDescendants() do if (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) and j.Name==targetName then target=j break end end
   if sourceJoint and target then
    local keys={}
    for _,kf in track._keyframes:GetChildren() do local value=kf:FindFirstChild("Values") and kf.Values:FindFirstChild("0")
     if tonumber(kf.Name) and value and value:IsA("CFrameValue") then table.insert(keys,{frame=tonumber(kf.Name),cf=value.Value}) end
    end
    table.sort(keys,function(a,b) return a.frame<b.frame end)
    table.insert(tracks,{joint=target,original=target.Transform,keys=keys,sourceC0=sourceJoint.C0,sourceC1=sourceJoint.C1,name=name})
   end
  end
 end
 for _,side in {"Left","Right"} do
  for _,j in char:GetDescendants() do
   if (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) and j.Name==side.."Elbow" then
    table.insert(tracks,{joint=j,original=j.Transform,name=side.." Elbow",keys={}})
   end
  end
 end
 local extras={LeftWrist="Left Wrist",RightWrist="Right Wrist",LeftKnee="Left Knee",RightKnee="Right Knee",LeftAnkle="Left Ankle",RightAnkle="Right Ankle",Root="Pelvis"}
 for _,j in char:GetDescendants() do
  if (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) and extras[j.Name] then
   table.insert(tracks,{joint=j,original=j.Transform,name=extras[j.Name],keys={}})
  end
 end
 for _,t in tracks do t.smoothed=t.joint.Transform end
 tool:SetAttribute("AnimatedJoints",#tracks)
end
local function sample(keys,frame)
 if frame<=keys[1].frame then return keys[1].cf end
 for i=1,#keys-1 do if frame<=keys[i+1].frame then
  return keys[i].cf:Lerp(keys[i+1].cf,(frame-keys[i].frame)/math.max(1,keys[i+1].frame-keys[i].frame))
 end end return keys[#keys].cf
end
-- Mirror the original sweep in anatomical space, swapping left/right tracks.
local function mirroredSweepPose(track,frame,progress)
 -- Reuse only the original windup and cut, stopping before its spinning follow-through.
 local function ease(t) t=math.clamp(t,0,1) return t*t*(3-2*t) end
 if progress<.30 then frame=8+10*ease(progress/.30)
 else frame=18+10*ease((progress-.30)/.40) end
 local swap={["Left Arm"]="Right Arm",["Right Arm"]="Left Arm"}
 local sourceName=swap[track.name] or track.name
 local source
 for _,candidate in tracks do if candidate.name==sourceName and #candidate.keys>0 then source=candidate break end end
 if track.name:find("Leg") or track.name:find("Knee") or track.name:find("Ankle") or track.name=="Pelvis" then
  return authoredPose(2,track.name,math.min(progress,1))
 end
 if not source then return authoredPose(2,track.name,math.min(progress,1)) end
 local key=sample(source.keys,frame)
 local motion=(source.sourceC0*(key:Inverse()*source.sourceC1)*source.sourceC0:Inverse()).Rotation
 local _,_,_,a,b,c,d,e,f,g,h,i=motion:GetComponents()
 local mirrored=CFrame.new(0,0,0,a,-b,-c,-d,e,f,-g,h,i)
 if track.name=="Torso" then
  local _,yaw,_=mirrored:ToOrientation()
  local pitch=math.clamp(-math.asin(math.clamp(mirrored.LookVector.Y,-1,1)),math.rad(-14),math.rad(14))
  -- Keep the original lean and rhythm, replacing the full turn with a weight shift.
  mirrored=CFrame.Angles(pitch,math.sin(yaw)*math.rad(24),0)
 elseif track.name=="Head" then
  local _,yaw,_=mirrored:ToOrientation()
  mirrored=CFrame.identity
 end
 return mirrored
end
local function emitOriginal(stage,phase)
 if not originalLibrary or not equipped then return end
 for i=#liveEffects,1,-1 do if not liveEffects[i].Parent then table.remove(liveEffects,i) end end
 local folder=OriginalVFX.Spawn(originalLibrary,stage,root,char,stage.impactPoint,phase)
 table.insert(liveEffects,folder)
end

local attack
attack=function(previewHit,previewSpeed)
 if not Rules.CanUse(player) or tool:GetAttribute("SkillActive") then return end
 if not equipped or not ready or not comboMotion or not char or not hum or hum.Health<=0 then return end
 local activeMotion=comboMotion
 if busy then if not previewHit then queued=true end return end
 if os.clock()-lastEnd>1.1 then combo=0 end
 combo=previewHit or (combo%3+1)
 local hit=combo local stage=table.clone(stages[hit]) local token=serial
 local speed=previewHit and math.clamp(previewSpeed or 1,.25,1.5) or 1
 stage.duration=stage.duration/speed
 tool:SetAttribute("PreviewSpeed",speed)
 switchHand(hit>=2 and "Right" or "Left",hit==3 and "Slam" or "Sweep",speed)
 if not previewHit then game.ReplicatedStorage:WaitForChild("InkM1Remote"):FireServer("Attack",hit) end
 busy=true queued=false tool:SetAttribute("Combo",hit) tool:SetAttribute("Attacking",true)
 if ribbonRenderer then ribbonRenderer:Start(stage,hit) end
 activeMotion:Begin(hit)
 tool:SetAttribute("AttackVariant",stage.name)
 text(hit.."/3 • "..stage.name)
 previousWalk=hum.WalkSpeed previousJump=hum.JumpPower
 hum.WalkSpeed=math.min(previousWalk,8) hum.JumpPower=0
 local diveStarted=false
 stage.impactPoint=nil
 local staffTipLocal=Vector3.new(0,0,5.5)
 local staffGround,staffTipWorld
 local staffRay=RaycastParams.new() staffRay.FilterType=Enum.RaycastFilterType.Exclude staffRay.FilterDescendantsInstances={char,table.unpack(liveEffects)}
 local initialSlamDirection=tool.Brush.Handle.CFrame.ZVector
 local spinStartRotation=root.CFrame.Rotation
 local start=os.clock() local pauseUntil=0 local cue1=false local cue2=false local diagonalCue=false local previousDiagonalTip
 driver=Run.PreSimulation:Connect(function(dt)
  if not equipped or serial~=token or not root.Parent or hum.Health<=0 then cleanup() return end
  if os.clock()<pauseUntil then
   for _,t in tracks do if t.joint.Parent then t.joint.Transform=t.smoothed end end
   return
  end
  tool:SetAttribute("HitPause",false)
  local progress=(os.clock()-start)/stage.duration local frame=math.min(progress,1)*66
  activeMotion:StepRoot(math.min(progress,1))
  for _,t in tracks do if t.joint.Parent then
   local pose=activeMotion:Pose(hit,t.name,math.min(progress,1))
   local entry=math.clamp(progress/.07,0,1)
   local exit=math.clamp((1-progress)/.06,0,1)
   local weight=math.min(entry,exit)
   local base=t.original
   local target=base:Lerp(pose,weight)
   local response=progress>stage.contact-.12 and progress<stage.contact+.14 and 45 or 24
   t.smoothed=target
   t.joint.Transform=t.smoothed
  end end

  if brushTrail then brushTrail.Enabled=progress>.22 and progress<.82 end
  if supportIK then
   local target=hit==3 and progress>.1 and progress<.87 and .9 or 0
   supportIK.Weight=supportIK.Weight+(target-supportIK.Weight)*(1-math.exp(-18*math.min(dt,.05)))
  end
  if not cue1 and frame>=2 then
   cue1=true
   if not stage.diagonal then emitOriginal(stage,"Windup") end
  end
  if stage.diagonal then
   local tip=root.CFrame:PointToObjectSpace(tool.Brush.Handle.CFrame:PointToWorldSpace(staffTipLocal))
   if not diagonalCue and progress>=.38 and previousDiagonalTip
    and tip.X<previousDiagonalTip.X then
    diagonalCue=true
    tool:SetAttribute("DiagonalEffectProgress",progress)
    emitOriginal(stage,"Stroke")
   end
   previousDiagonalTip=tip
  end
  local impactReady=hit~=3 and progress>=stage.contact
  if hit==3 then
   local handle=tool.Brush:FindFirstChild("Handle")
   if handle then
    staffTipWorld=handle.CFrame:PointToWorldSpace(staffTipLocal)
    staffGround=workspace:Raycast(staffTipWorld+Vector3.yAxis*7,-Vector3.yAxis*30,staffRay)
    if staffGround then
     local touching=staffTipWorld.Y<=staffGround.Position.Y+.18
     impactReady=progress>=stage.contact and (touching or progress>=stage.contact+.035)
     if impactReady and not cue2 then
      stage.impactPoint=staffGround.Position
      tool:SetAttribute("StaffImpactPoint",staffGround.Position)
      tool:SetAttribute("StaffTipAtImpact",staffTipWorld)
      tool:SetAttribute("ImpactSource","InkStaffTip")
     end
    end
   end
  end
  if not cue2 and impactReady then cue2=true emitOriginal(stage,"Strike") tool:SetAttribute("LastImpact",hit)
   if hit==3 then
    tool:SetAttribute("SlamPhase","Impact")
    pauseUntil=os.clock()+.05 start+=.05
    tool:SetAttribute("HitPause",true)
   end
  end
  if progress>=1 then
   driver:Disconnect() driver=nil
   clearPreviewGravity()
   activeMotion:Finish()
   -- Preserve the final pose; the rest driver blends it back into locomotion.
   if brushTrail then brushTrail.Enabled=false end
   if supportIK then supportIK.Weight=0 end
   hum.WalkSpeed=previousWalk hum.JumpPower=previousJump previousWalk=nil
   if previousAutoRotate~=nil then hum.AutoRotate=previousAutoRotate previousAutoRotate=nil end
   busy=false lastEnd=os.clock() tool:SetAttribute("Attacking",false)
   -- The next attack changes hands during its windup, after the follow-through.
   text(hit==3 and "Finisher • recovering" or "M1 • click for next hit")
   local shouldChain=queued queued=false
   if hit==3 then
    busy=true
    task.delay(.4,function() if token~=serial then return end busy=false combo=0 queued=false tool:SetAttribute("Combo",0) text("M1 • Ink Brush ready") end)
   elseif shouldChain then task.defer(attack) end
  end
 end)
end
tool.Equipped:Connect(function()
 cleanup() equipped=true
 local equipToken=serial
 local equipCharacter=player.Character
 if not equipCharacter then return end
 char=equipCharacter
 hum=char:WaitForChild("Humanoid") root=char:WaitForChild("HumanoidRootPart")
 local function currentEquip() return equipped and serial==equipToken and tool.Parent==equipCharacter end
 local deadline=os.clock()+3
 repeat task.wait() until not currentEquip() or char:FindFirstChild("InkBrushGrip",true) or os.clock()>deadline
 if not currentEquip() then return end
 gather()
 comboMotion=ComboMotion.New(char,root,tool)
 local effectsOK,effects=pcall(OriginalVFX.Build)
 if not currentEquip() then return end
 originalLibrary=effectsOK and effects or nil
 if not effectsOK then warn("[InkM1] Optional ink effects unavailable: "..tostring(effects)) end
 local ribbonOK,ribbon=pcall(CurvedRibbon.New,tool,char)
 if not currentEquip() then if ribbonOK and ribbon then ribbon:Destroy() end return end
 ribbonRenderer=ribbonOK and ribbon or nil
 if not ribbonOK then warn("[InkM1] Optional brush ribbon unavailable: "..tostring(ribbon)) end
 tool:SetAttribute("VFXLibrary","OriginalInkVFX")
 local handle=tool.Brush:FindFirstChild("Handle")
 if handle then
  -- Keep the original textured ink trails; omit the wide untextured sheet.
  -- Left arm is free for balance; the right hand alone controls the brush.
 end
 restDriver=Run.PreSimulation:Connect(function(dt)
  if not equipped or not hum.Parent then return end
  if tool:GetAttribute("Attacking") then return end
  local hand=tool:GetAttribute("BrushHand") or "Left"
  for _,t in tracks do if t.joint.Parent then
   local animation=t.joint.Transform
   if t.lastOutput and animation==t.lastOutput then animation=t.original end
   local baseline=t.name=="Handle" and CFrame.identity or animation
   local holding=t.name==hand.." Arm" and CFrame.Angles(math.rad(16),0,math.rad(hand=="Left" and -12 or 12))
     or (t.name==hand.." Elbow" and CFrame.Angles(math.rad(-28),0,0) or CFrame.identity)
   local target=baseline*holding
   t.smoothed=(t.smoothed or target):Lerp(target,1-math.exp(-18*math.min(dt,.05)))
   t.joint.Transform=t.smoothed
   t.lastOutput=t.smoothed
  end end
 end)
 gui=Instance.new("ScreenGui") gui.Name="InkM1HUD" gui.ResetOnSpawn=false gui.Parent=player.PlayerGui gui.Enabled=not Rules.UseScroll()
 label=Instance.new("TextLabel",gui) label.AnchorPoint=Vector2.new(.5,1) label.Position=UDim2.fromScale(.5,.88) label.Size=UDim2.fromOffset(340,42)
 label.BackgroundColor3=Color3.fromRGB(22,24,29) label.BackgroundTransparency=.15 label.TextColor3=Color3.new(1,1,1) label.TextSize=18
 Instance.new("UICorner",label) text("M1 • Ink Brush ready")
 if Run:IsStudio() and tool:GetAttribute("EnableInkPreview")==true then
  local panel=Instance.new("Frame",gui) panel.Name="AttackPreviewPanel"
  panel.AnchorPoint=Vector2.new(1,.5) panel.Position=UDim2.new(1,-18,.5,0)
  panel.Size=UDim2.fromOffset(206,264) panel.BackgroundColor3=Color3.fromRGB(22,24,29)
  panel.BackgroundTransparency=.12 Instance.new("UICorner",panel)
  local title=Instance.new("TextLabel",panel) title.BackgroundTransparency=1
  title.Position=UDim2.fromOffset(10,8) title.Size=UDim2.fromOffset(186,30)
  title.Text="Attack preview" title.TextSize=18 title.Font=Enum.Font.GothamBold title.TextColor3=Color3.new(1,1,1)
  local speed=1
  local function button(name,y,caption)
   local b=Instance.new("TextButton",panel) b.Name=name b.Position=UDim2.fromOffset(10,y)
   b.Size=UDim2.fromOffset(186,36) b.BackgroundColor3=Color3.fromRGB(48,51,63)
   b.TextColor3=Color3.new(1,1,1) b.TextSize=14 b.Font=Enum.Font.GothamMedium b.Text=caption
   Instance.new("UICorner",b) return b
  end
  for i,title in {"1 · Ink Sweep","2 · Mirrored Sweep","3 · Jump Slam"} do
   local index=i
   button("PreviewAttack"..i,40+(i-1)*42,title).Activated:Connect(function()
    if busy then return end attack(index,speed)
   end)
  end
  local speedText=Instance.new("TextLabel",panel)
  speedText.Name="SpeedLabel" speedText.BackgroundTransparency=1
  speedText.Position=UDim2.fromOffset(10,170) speedText.Size=UDim2.fromOffset(186,25)
  speedText.TextColor3=Color3.new(1,1,1) speedText.TextSize=14
  local bar=Instance.new("Frame",panel) bar.Name="PreviewSpeedSlider"
  bar.Position=UDim2.fromOffset(17,204) bar.Size=UDim2.fromOffset(172,7)
  bar.BackgroundColor3=Color3.fromRGB(76,80,94) bar.Active=true Instance.new("UICorner",bar)
  local fill=Instance.new("Frame",bar) fill.Name="Fill"
  fill.BorderSizePixel=0 fill.BackgroundColor3=Color3.fromRGB(160,170,210)
  fill.Size=UDim2.fromScale(.6,1) Instance.new("UICorner",fill)
  local knob=Instance.new("Frame",bar) knob.Name="Handle" knob.Active=true
  knob.AnchorPoint=Vector2.new(.5,.5) knob.Position=UDim2.fromScale(.6,.5)
  knob.Size=UDim2.fromOffset(17,17) knob.BackgroundColor3=Color3.fromRGB(235,238,250)
  Instance.new("UICorner",knob).CornerRadius=UDim.new(1,0)
  local limits=Instance.new("TextLabel",panel) limits.BackgroundTransparency=1
  limits.Position=UDim2.fromOffset(10,217) limits.Size=UDim2.fromOffset(186,17)
  limits.Text="0.25×                          1.50×"
  limits.TextColor3=Color3.fromRGB(180,185,195) limits.TextSize=11
  local function setSpeed(value)
   speed=math.clamp(math.round(value*20)/20,.25,1.5)
   local alpha=(speed-.25)/1.25
   fill.Size=UDim2.fromScale(alpha,1) knob.Position=UDim2.fromScale(alpha,.5)
   speedText.Text=string.format("Preview speed: %.2f×",speed)
   tool:SetAttribute("SelectedPreviewSpeed",speed)
  end
  local inputService=game:GetService("UserInputService")
  local dragging=false local touch
  local function update(x)
   local alpha=math.clamp((x-bar.AbsolutePosition.X)/math.max(1,bar.AbsoluteSize.X),0,1)
   setSpeed(.25+alpha*1.25)
  end
  local function begin(input)
   if input.UserInputType==Enum.UserInputType.MouseButton1 or input.UserInputType==Enum.UserInputType.Touch then
    dragging=true touch=input.UserInputType==Enum.UserInputType.Touch and input or nil
    update(input.Position.X)
   end
  end
  bar.InputBegan:Connect(begin) knob.InputBegan:Connect(begin) fill.InputBegan:Connect(begin)
  local changed=inputService.InputChanged:Connect(function(input)
   if dragging and (input==touch or input.UserInputType==Enum.UserInputType.MouseMovement) then update(input.Position.X) end
  end)
  local ended=inputService.InputEnded:Connect(function(input)
   if input==touch or input.UserInputType==Enum.UserInputType.MouseButton1 then dragging=false touch=nil end
  end)
  gui.Destroying:Once(function() changed:Disconnect() ended:Disconnect() end)
  setSpeed(1)
  local hint=Instance.new("TextLabel",panel) hint.BackgroundTransparency=1
  hint.Position=UDim2.fromOffset(8,242) hint.Size=UDim2.fromOffset(190,16)
  hint.Text="Select an attack to play it alone" hint.TextColor3=Color3.fromRGB(180,185,195) hint.TextSize=11
 end
 ready=true
 tool:SetAttribute("M1Ready",true)
end)
tool.Unequipped:Connect(function() equipped=false cleanup() end)
tool.Activated:Connect(function() attack() end)
local test=Instance.new("BindableEvent",tool) test.Name="InkM1Activate" test.Event:Connect(attack)
player.CharacterRemoving:Connect(function() equipped=false cleanup() end)

if Run:IsStudio() and tool:GetAttribute("EnableInkPreview")==true then
 local preview=Instance.new("BindableEvent",tool) preview.Name="InkPreviewAttack"
 preview.Event:Connect(function(index,speed)
  if type(index)=="number" and index%1==0 and index>=1 and index<=3 and not busy then attack(index,speed) end
 end)
end


game.ReplicatedStorage:WaitForChild("InkM1Remote").OnClientEvent:Connect(function(action,value)if action=="ResetCombo" and type(value)=="number" then combo=value end end)

