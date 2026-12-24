-- Server-only adapter to the existing Qi Cultivation progression and PvE combat.
local Players=game:GetService('Players')
local Core=require(script.Parent.CombatCore)
local Rules=require(game.ReplicatedStorage.InkM1Assets.InkQiRules)
local Combat={} local tokens={}
function Combat.CanHit(player,model)
 if not model or model==player.Character then return false end
 local monsters=workspace:FindFirstChild('Monsters')
 return monsters~=nil and model:IsDescendantOf(monsters) and model:FindFirstChild('HumanoidRootPart')~=nil
end
function Combat.Damage(player,model,amount,kind,knockback)
 if not Combat.CanHit(player,model) then return false end
 local h=model:FindFirstChildOfClass('Humanoid') if not h or h.Health<=0 then return false end
 Core.dealDamage(player,model,amount,kind or 'sword',knockback or 0)
 return true
end
function Combat.CanBegin(player)
 return Rules.CanUse(player) and (not player.Character or os.clock()>=(player.Character:GetAttribute('InkCombatBusyUntil') or 0))
end
function Combat.Busy(player,duration)
 local token=(tokens[player] or 0)+1 tokens[player]=token
 player:SetAttribute('InkCasting',true) player:SetAttribute('Casting',true)
 local c=player.Character if c then c:SetAttribute('InkCombatBusyUntil',os.clock()+duration) end
 task.delay(duration,function()if tokens[player]==token then Combat.Clear(player) end end)
 return token
end
function Combat.Clear(player)
 tokens[player]=(tokens[player] or 0)+1
 player:SetAttribute('InkCasting',nil) player:SetAttribute('Casting',nil)
 local c=player.Character if c then c:SetAttribute('InkCombatBusyUntil',nil) end
end
Players.PlayerRemoving:Connect(function(p)tokens[p]=nil end)
local function watch(player)
 local function character(c)c.ChildRemoved:Connect(function(o)if o:IsA('Tool') and o:GetAttribute('InkSwingWeapon') then Combat.Clear(player) end end)end
 player.CharacterAdded:Connect(character) if player.Character then character(player.Character) end
end
Players.PlayerAdded:Connect(watch) for _,p in Players:GetPlayers() do watch(p) end
return Combat

