local Timeline={Duration=3.6,Impact=2.28,Launch=2.10,ImpactOffset=Vector3.new(0,-2.65,-12.8),ImpactRadius=14}
local keys={{0,0},{.38,1.05},{.95,2.1},{1.45,2.9},{1.62,3.25},{2.28,4.4},{2.37,4.405},{2.72,4.92},{3.6,5.8}}
local slopes={}
for i=1,#keys-1 do slopes[i]=(keys[i+1][2]-keys[i][2])/(keys[i+1][1]-keys[i][1]) end
local function tangent(i)
 if i==1 then return slopes[1] elseif i==#keys then return slopes[#slopes] end
 return 2/(1/slopes[i-1]+1/slopes[i])
end
function Timeline.ClipTime(t)
 if t<=0 then return 0 elseif t>=Timeline.Duration then return 5.8 end
 for i=1,#keys-1 do
  local a,b=keys[i],keys[i+1]
  if t<=b[1] then
   local h=b[1]-a[1] local u=(t-a[1])/h
   return (2*u^3-3*u^2+1)*a[2]+(u^3-2*u^2+u)*h*tangent(i)+(-2*u^3+3*u^2)*b[2]+(u^3-u^2)*h*tangent(i+1)
  end
 end
 return 5.8
end
function Timeline.ResolveImpact(origin,ignore)
 local point=origin:PointToWorldSpace(Timeline.ImpactOffset)
 local skipped=table.clone(ignore or {})
 local ray=RaycastParams.new() ray.FilterType=Enum.RaycastFilterType.Exclude
 for _=1,8 do
  ray.FilterDescendantsInstances=skipped
  local result=workspace:Raycast(point+Vector3.yAxis*20,-Vector3.yAxis*64,ray)
  if not result then return point end
  local actor=result.Instance:FindFirstAncestorOfClass("Model")
  while actor and not actor:FindFirstChildOfClass("Humanoid") do actor=actor.Parent and actor.Parent:FindFirstAncestorOfClass("Model") end
  if actor then table.insert(skipped,actor) else return result.Position end
 end
 return point
end
function Timeline.RootDistance(t)
 local u=math.clamp((t-1.56)/.72,0,1) return 6.2*u*u*(3-2*u)
end
function Timeline.RootCFrame(origin,t,scale,landingY)
 local u=math.clamp((t-2.10)/.18,0,1) u=u*u*(3-2*u)
 return origin*CFrame.new(0,(landingY or 0)*u,-Timeline.RootDistance(t)*(scale or 1))
end
return Timeline



