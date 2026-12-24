-- Evaluated Blender transforms, sampled at 30 Hz with quaternion interpolation.
local data=require(script.Parent:WaitForChild('InkDragonV10Data'))
local Playback={Data=data}
local cachedTime,cached
local function cf(v) return CFrame.new(table.unpack(v)) end
function Playback.Sample(t)
 if cachedTime==t then return cached end
 local rows=data.rows local lo,hi=1,#rows
 while hi-lo>1 do local mid=math.floor((lo+hi)/2) if rows[mid][1]<=t then lo=mid else hi=mid end end
 local a,b=rows[lo],rows[hi] local u=math.clamp((t-a[1])/math.max(.000001,b[1]-a[1]),0,1)
 local result={dragon={},character={}}
 for i,n in data.bones do result.dragon[n]=cf(a[2][i]):Lerp(cf(b[2][i]),u) end
 for i,n in data.joints do result.character[n]=cf(a[3][i]):Lerp(cf(b[3][i]),u) end
 local av,bv=Vector3.new(table.unpack(a[4])),Vector3.new(table.unpack(b[4]))
 result.direction=av:Lerp(bv,u).Unit
 cachedTime=t cached=result return result
end
return Playback



