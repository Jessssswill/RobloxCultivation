-- Rune sisik ikan Klan Xue di tembok: berdenyut pelan & samar (2026-11-28: dulu 0.55<->0.12, terlalu terang dari jauh), sesekali gelombang kilat menyapu.
local CS = game:GetService("CollectionService")
local TS = game:GetService("TweenService")
local parts = CS:GetTagged("ChiyanRune")
for _, p in parts do
	p.Transparency = 0.82
	TS:Create(p, TweenInfo.new(4.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), {Transparency = 0.6}):Play()
end
