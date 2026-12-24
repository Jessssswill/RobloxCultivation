-- Authored mesh sweeps provide the brush stroke without editable mesh access.
local Ribbon={}
function Ribbon.New() return {Start=function() end,Destroy=function() end} end
return Ribbon