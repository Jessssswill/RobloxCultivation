local tool=script.Parent
local remote=tool:WaitForChild("ChangeBrushHand")
local clips=game.ReplicatedStorage:WaitForChild("InkM1Assets"):WaitForChild("ComboAnimations")
local grip
local function detach() if grip then grip:Destroy() grip=nil end end
local function setHand(character,index)
 local data=clips:FindFirstChild(tostring(index))
 if not data then return end
 local hand=character:FindFirstChild(data:GetAttribute("Hand"))
 local handle=tool:FindFirstChild("Brush") and tool.Brush:FindFirstChild("Handle")
 if not hand or not handle then return end
 if not grip then grip=Instance.new("Motor6D") grip.Name="InkBrushGrip" end
 grip.Part0=hand grip.Part1=handle grip.C0=data:GetAttribute("GripC0") grip.C1=data:GetAttribute("GripC1") grip.Parent=hand
 tool:SetAttribute("BrushHand",index==1 and "Left" or "Right")
end
tool.Equipped:Connect(function() detach() setHand(tool.Parent,1) end)
remote.OnServerEvent:Connect(function(player,side,style)
 if tool.Parent~=player.Character then return end
 local index=style=="Combo1" and 1 or (style=="Combo2" and 2 or (style=="Combo3" and 3))
 if not index then return end
 setHand(player.Character,index)
end)
tool.Unequipped:Connect(detach)
tool.Destroying:Connect(detach)
