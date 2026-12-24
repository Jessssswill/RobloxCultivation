-- Blender v10 camera cuts, in real seconds, including its selected opening.
local rows=require(script.Parent.InkDragonV10Camera)
local Shots={}
local function vec(v)return Vector3.new(table.unpack(v))end
function Shots.Sample(t,origin,dragon,impact)
 local lo,hi=1,#rows
 while hi-lo>1 do local m=math.floor((lo+hi)/2) if rows[m][1]<=t then lo=m else hi=m end end
 local a,b=rows[lo],rows[hi] local u=math.clamp((t-a[1])/math.max(.00001,b[1]-a[1]),0,1)
 -- Do not interpolate between the shots on either side of a hard cut.
 local gap=(vec(a[2])-vec(b[2])).Magnitude
 if gap>2 then u=t<b[1] and 0 or 1 end
 local position=origin:PointToWorldSpace(vec(a[2]):Lerp(vec(b[2]),u))
 local target=origin:PointToWorldSpace(vec(a[3]):Lerp(vec(b[3]),u))
 local fov=a[4]+(b[4]-a[4])*u
 local blend=math.clamp((t-2.10)/.18,0,1) blend=blend*blend*(3-2*blend)
 local adjustment=impact and impact-origin:PointToWorldSpace(Vector3.new(0,-2.65,-12.8)) or Vector3.zero
 position+=adjustment*blend target+=adjustment*blend
 local age=t-2.28 local shake=age>=0 and math.exp(-age*18) or 0
 position+=origin.RightVector*math.sin(t*119)*.30*shake+Vector3.yAxis*math.sin(t*137)*.18*shake
 return position,target,fov,"",math.rad(.7)*math.sin(t*91)*shake
end
return Shots

