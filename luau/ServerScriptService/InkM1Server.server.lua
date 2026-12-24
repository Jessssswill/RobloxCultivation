local Players=game:GetService('Players')
local RS=game:GetService('ReplicatedStorage')
local Combat=require(script.Parent.InkQiCombat)
local remote=RS:FindFirstChild('InkM1Remote') or Instance.new('RemoteEvent') remote.Name='InkM1Remote' remote.Parent=RS
local states={}
local duration={.9346,.9346,1.95} local contact={.57,.57,.495726469} local damage={12,14,22}
local function modelFor(part)
 local m=part
 while m and m~=workspace do if m:IsA('Model') and m:FindFirstChildOfClass('Humanoid') then return m end m=m.Parent end
end
remote.OnServerEvent:Connect(function(player,action,index)
 if action~='Attack' or type(index)~='number' or index%1~=0 or index<1 or index>3 then return end
 if not Combat.CanBegin(player) then return end
 local c=player.Character local root=c and c:FindFirstChild('HumanoidRootPart') local t=c and c:FindFirstChild('Ink Brush')
 if not root or not t then return end
 local now=os.clock();local s=states[player] or {combo=0,lastEnd=-10,generation=0}
 if now-s.lastEnd>1.15 then s.combo=0 end
 local expected=s.combo%3+1
 if index~=expected then remote:FireClient(player,'ResetCombo',expected-1) return end
 s.combo=index s.lastEnd=now+duration[index] s.generation+=1 states[player]=s local token=s.generation
 Combat.Busy(player,math.max(.1,duration[index]-.06))
 local start=workspace:GetServerTimeNow();remote:FireAllClients('Begin',player,index,start)
 task.delay(duration[index]*contact[index],function()
  if states[player]~=s or s.generation~=token or t.Parent~=c or not root.Parent or c.Humanoid.Health<=0 then return end
  local params=OverlapParams.new()params.FilterType=Enum.RaycastFilterType.Exclude params.FilterDescendantsInstances={c}
  local cf=root.CFrame*CFrame.new(0,index==3 and -1.5 or 0,-4.5)
  local seen={}
  for _,part in workspace:GetPartBoundsInBox(cf,Vector3.new(index==3 and 14 or 12,10,11),params) do
   local m=modelFor(part)
   if m and not seen[m] and Combat.CanHit(player,m) then
    seen[m]=true
    local target=m:FindFirstChild('HumanoidRootPart')
    local ray=RaycastParams.new()ray.FilterType=Enum.RaycastFilterType.Exclude ray.FilterDescendantsInstances={c,m}ray.RespectCanCollide=true
    if target and not workspace:Raycast(root.Position,target.Position-root.Position,ray) then Combat.Damage(player,m,damage[index],'combo',index==3 and 28 or 10) end
   end
  end
 end)
end)
Players.PlayerRemoving:Connect(function(p)states[p]=nil end)

