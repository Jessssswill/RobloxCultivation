local Rules={}
function Rules.CanUse(player)
 local c=player.Character local h=c and c:FindFirstChildOfClass('Humanoid')
 if not h or h.Health<=0 or h.RigType~=Enum.HumanoidRigType.R15 then return false end
 local t=c:FindFirstChild('Ink Brush') if not t or not t:GetAttribute('InkSwingWeapon') then return false end
 for _,n in {'Meditating','Flying','Mounted','SteedCalling','SwordRiding','SwordCalling','DemonForm','DemonCharging'} do if player:GetAttribute(n) then return false end end
 if player:GetAttribute('Casting') and not player:GetAttribute('InkCasting') then return false end
 if c:GetAttribute('Blocking') or (c:GetAttribute('StunUntil') or 0)>os.clock() then return false end
 return true
end
function Rules.UseScroll()
 local input=game:GetService('UserInputService')
 return game.ReplicatedStorage:GetAttribute('InkQiScrollIntegrated') and not(input.TouchEnabled and not input.KeyboardEnabled)
end
return Rules

