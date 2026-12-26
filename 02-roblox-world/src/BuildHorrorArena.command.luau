--!strict
--[[
  BuildHorrorArena.command.luau
  Paste into the Roblox Studio Command Bar to reconstruct the exact
  "Barney (beta)" Horror Arena, Lighting, Patrol Waypoints, SpawnLocation,
  and StarterPack Flashlight Tool.

  After running this script, copy the 5 runtime scripts from 02-roblox-world/src/
  into their matching services (ReplicatedStorage, ServerScriptService,
  StarterPlayerScripts, StarterPack.Flashlight, and Workspace.HorrorArena).
]]

local Lighting = game:GetService("Lighting")
local StarterPack = game:GetService("StarterPack")

-- ============================================================================
-- 1. HORROR LIGHTING & ATMOSPHERE
-- ============================================================================
Lighting.ClockTime = 0
Lighting.Brightness = 0.55
Lighting.Ambient = Color3.fromRGB(36, 42, 46)
Lighting.OutdoorAmbient = Color3.fromRGB(26, 32, 36)
Lighting.GlobalShadows = true

for _, child in Lighting:GetChildren() do
	if child:IsA("Atmosphere") or child:IsA("ColorCorrectionEffect") or child:IsA("BloomEffect") or child:IsA("BlurEffect") then
		child:Destroy()
	end
end

local atmo = Instance.new("Atmosphere")
atmo.Name = "Atmosphere"
atmo.Density = 0.32
atmo.Offset = 0.12
atmo.Color = Color3.fromRGB(28, 36, 40)
atmo.Decay = Color3.fromRGB(10, 14, 16)
atmo.Glare = 0.15
atmo.Haze = 3.2
atmo.Parent = Lighting
local cc = Instance.new("ColorCorrectionEffect")
cc.Name = "ColorCorrection"
cc.Brightness = 0
cc.Contrast = 0.18
cc.Saturation = -0.15
cc.TintColor = Color3.fromRGB(228, 238, 236)
cc.Parent = Lighting
local bloom = Instance.new("BloomEffect")
bloom.Name = "Bloom"
bloom.Intensity = 0.35
bloom.Size = 20
bloom.Threshold = 1.1
bloom.Parent = Lighting
local blur = Instance.new("BlurEffect")
blur.Name = "HorrorBlur"
blur.Size = 0
blur.Parent = Lighting

-- ============================================================================
-- 2. HORROR ARENA GEOMETRY, PROPS, STAGE & LIGHTING
-- ============================================================================
local oldArena = workspace:FindFirstChild("HorrorArena")
if oldArena then oldArena:Destroy() end

local arena = Instance.new("Model")
arena.Name = "HorrorArena"

local function makePart(spec: {
	Name: string,
	Size: Vector3,
	Position: Vector3,
	Orientation: Vector3?,
	Color: Color3,
	Material: Enum.Material,
	Transparency: number?,
	CanCollide: boolean?,
	Shape: Enum.PartType?,
}): Part
	local p = Instance.new("Part")
	p.Name = spec.Name
	p.Anchored = true
	p.Size = spec.Size
	p.CFrame = CFrame.new(spec.Position)
		* CFrame.fromOrientation(
			math.rad(if spec.Orientation then spec.Orientation.X else 0),
			math.rad(if spec.Orientation then spec.Orientation.Y else 0),
			math.rad(if spec.Orientation then spec.Orientation.Z else 0)
		)
	p.Color = spec.Color
	p.Material = spec.Material
	p.Transparency = spec.Transparency or 0
	p.CanCollide = if spec.CanCollide ~= nil then spec.CanCollide else true
	if spec.Shape then p.Shape = spec.Shape end
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = arena
	return p
end

makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(24.82, 1.5, -17.38), Orientation = Vector3.new(0, -15, 0), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(19.7, 4.2, 2.3), Orientation = Vector3.new(-10.68, -40.85, 87.11), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "Crate_3", Size = Vector3.new(5.5, 5, 5.5), Position = Vector3.new(34, 2.5, -2), Orientation = Vector3.new(0, 8, 0), Color = Color3.fromRGB(78, 56, 38), Material = Enum.Material.WoodPlanks })
makePart({ Name = "ExitDoorFrame", Size = Vector3.new(10, 13, 1.2), Position = Vector3.new(0, 6.5, 68.3), Color = Color3.fromRGB(45, 32, 30), Material = Enum.Material.Metal })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(-12.23, 1.86, -7.26), Orientation = Vector3.new(57.17, 51.22, 58.29), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
local p6 = makePart({ Name = "StageBanner", Size = Vector3.new(26, 4.2, 0.4), Position = Vector3.new(0, 20.8, -46), Orientation = Vector3.new(0, 0, -4), Color = Color3.fromRGB(78, 34, 88), Material = Enum.Material.Fabric })
do local sg = Instance.new("SurfaceGui"); sg.Face = Enum.NormalId.Back; sg.Parent = p6; local lbl = Instance.new("TextLabel"); lbl.Size = UDim2.fromScale(1, 1); lbl.BackgroundTransparency = 1; lbl.Text = "HAPPY PLAYTIME!  COME PLAY!"; lbl.TextColor3 = Color3.fromRGB(190, 215, 78); lbl.TextScaled = true; lbl.Font = Enum.Font.Creepster; lbl.Parent = sg end
local p7 = makePart({ Name = "FloorFogNode", Size = Vector3.new(2, 0.5, 2), Position = Vector3.new(-18, 1.2, 0), Color = Color3.fromRGB(0, 0, 0), Material = Enum.Material.SmoothPlastic, Transparency = 1, CanCollide = false })
do local pe = Instance.new("ParticleEmitter"); pe.Name = "FloorFog"; pe.Color = ColorSequence.new(Color3.fromRGB(36, 48, 52)); pe.Size = NumberSequence.new(10, 16); pe.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 0.86), NumberSequenceKeypoint.new(1, 1)}); pe.Lifetime = NumberRange.new(6, 10); pe.Rate = 4; pe.Speed = NumberRange.new(0.4, 1.2); pe.Parent = p7 end
makePart({ Name = "PartyTableTop_1", Size = Vector3.new(8, 0.5, 4.5), Position = Vector3.new(-16.28, 2.23, -6.59), Orientation = Vector3.new(57.17, 51.22, 58.29), Color = Color3.fromRGB(92, 48, 96), Material = Enum.Material.Fabric })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(-17.79, 1.5, 27.34), Orientation = Vector3.new(0, 18, 0), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "Crate_1", Size = Vector3.new(5, 5, 5), Position = Vector3.new(-22, 2.5, -24), Orientation = Vector3.new(0, 14, 0), Color = Color3.fromRGB(78, 56, 38), Material = Enum.Material.WoodPlanks })
makePart({ Name = "PartyTableTop_4", Size = Vector3.new(8, 0.5, 4.5), Position = Vector3.new(22, 3, -20), Orientation = Vector3.new(0, -15, 0), Color = Color3.fromRGB(92, 48, 96), Material = Enum.Material.Fabric })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(-11.32, 1.5, 25.24), Orientation = Vector3.new(0, 18, 0), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(-19.77, 1.74, -8.74), Orientation = Vector3.new(57.17, 51.22, 58.29), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(-13.75, 4.88, -8.48), Orientation = Vector3.new(57.17, 51.22, 58.29), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(25.75, 1.5, -20.86), Orientation = Vector3.new(0, -15, 0), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(-18.25, -1.28, -7.52), Orientation = Vector3.new(57.17, 51.22, 58.29), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(-16.68, 1.5, 30.76), Orientation = Vector3.new(0, 18, 0), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(18.62, -2.47, 3.03), Orientation = Vector3.new(-10.68, -40.85, 87.11), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "ExitBoard_1", Size = Vector3.new(12, 1.1, 0.5), Position = Vector3.new(0, 3.2, 67.5), Orientation = Vector3.new(0, 0, -9), Color = Color3.fromRGB(96, 70, 44), Material = Enum.Material.WoodPlanks })
makePart({ Name = "Crate_4", Size = Vector3.new(4.5, 5, 4.5), Position = Vector3.new(36, 2.5, 16), Orientation = Vector3.new(0, -18, 0), Color = Color3.fromRGB(78, 56, 38), Material = Enum.Material.WoodPlanks })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(17.38, 4.87, 4.97), Orientation = Vector3.new(-10.68, -40.85, 87.11), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "PartyTableTop_3", Size = Vector3.new(8, 0.5, 4.5), Position = Vector3.new(-14, 3, 28), Orientation = Vector3.new(0, 18, 0), Color = Color3.fromRGB(92, 48, 96), Material = Enum.Material.Fabric })
local p23 = makePart({ Name = "FloorFogNode", Size = Vector3.new(2, 0.5, 2), Position = Vector3.new(18, 1.2, 0), Color = Color3.fromRGB(0, 0, 0), Material = Enum.Material.SmoothPlastic, Transparency = 1, CanCollide = false })
do local pe = Instance.new("ParticleEmitter"); pe.Name = "FloorFog"; pe.Color = ColorSequence.new(Color3.fromRGB(36, 48, 52)); pe.Size = NumberSequence.new(10, 16); pe.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 0.86), NumberSequenceKeypoint.new(1, 1)}); pe.Lifetime = NumberRange.new(6, 10); pe.Rate = 4; pe.Speed = NumberRange.new(0.4, 1.2); pe.Parent = p23 end
local p24 = makePart({ Name = "FloorFogNode", Size = Vector3.new(2, 0.5, 2), Position = Vector3.new(0, 1.2, 24), Color = Color3.fromRGB(0, 0, 0), Material = Enum.Material.SmoothPlastic, Transparency = 1, CanCollide = false })
do local pe = Instance.new("ParticleEmitter"); pe.Name = "FloorFog"; pe.Color = ColorSequence.new(Color3.fromRGB(36, 48, 52)); pe.Size = NumberSequence.new(10, 16); pe.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 0.86), NumberSequenceKeypoint.new(1, 1)}); pe.Lifetime = NumberRange.new(6, 10); pe.Rate = 4; pe.Speed = NumberRange.new(0.4, 1.2); pe.Parent = p24 end
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(19.18, 1.5, -22.62), Orientation = Vector3.new(0, -15, 0), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(-10.21, 1.5, 28.66), Orientation = Vector3.new(0, 18, 0), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "PartyTableTop_2", Size = Vector3.new(8, 0.5, 4.5), Position = Vector3.new(16.88, 1.27, 3.01), Orientation = Vector3.new(-10.68, -40.85, 87.11), Color = Color3.fromRGB(92, 48, 96), Material = Enum.Material.Fabric })
local p28 = makePart({ Name = "FloorFogNode", Size = Vector3.new(2, 0.5, 2), Position = Vector3.new(0, 1.2, -26), Color = Color3.fromRGB(0, 0, 0), Material = Enum.Material.SmoothPlastic, Transparency = 1, CanCollide = false })
do local pe = Instance.new("ParticleEmitter"); pe.Name = "FloorFog"; pe.Color = ColorSequence.new(Color3.fromRGB(36, 48, 52)); pe.Size = NumberSequence.new(10, 16); pe.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 0.86), NumberSequenceKeypoint.new(1, 1)}); pe.Lifetime = NumberRange.new(6, 10); pe.Rate = 4; pe.Speed = NumberRange.new(0.4, 1.2); pe.Parent = p28 end
makePart({ Name = "ExitBoard_3", Size = Vector3.new(12, 1.1, 0.5), Position = Vector3.new(0, 8.6, 67.5), Orientation = Vector3.new(0, 0, 9), Color = Color3.fromRGB(96, 70, 44), Material = Enum.Material.WoodPlanks })
makePart({ Name = "ExitBoard_2", Size = Vector3.new(12, 1.1, 0.5), Position = Vector3.new(0, 5.8, 67.5), Color = Color3.fromRGB(96, 70, 44), Material = Enum.Material.WoodPlanks })
makePart({ Name = "Crate_2", Size = Vector3.new(3.8, 3.8, 3.8), Position = Vector3.new(-20, 6.8, -24), Orientation = Vector3.new(0, -22, 0), Color = Color3.fromRGB(78, 56, 38), Material = Enum.Material.WoodPlanks })
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(18.25, 1.5, -19.14), Orientation = Vector3.new(0, -15, 0), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
local p33 = makePart({ Name = "ExitSign", Size = Vector3.new(4.5, 1.4, 0.4), Position = Vector3.new(0, 14.5, 68.2), Color = Color3.fromRGB(190, 24, 24), Material = Enum.Material.Neon })
do local p33_l1 = Instance.new("PointLight"); p33_l1.Name = "PointLight"; p33_l1.Brightness = 2.2; p33_l1.Range = 24; p33_l1.Color = Color3.fromRGB(220, 32, 32); p33_l1.Shadows = false; p33_l1.Parent = p33 end
makePart({ Name = "TableLeg", Size = Vector3.new(0.4, 3, 0.4), Position = Vector3.new(16.3, -1.8, 5.7), Orientation = Vector3.new(-10.68, -40.85, 87.11), Color = Color3.fromRGB(48, 46, 52), Material = Enum.Material.Metal })
makePart({ Name = "Pillar_1", Size = Vector3.new(5, 28, 5), Position = Vector3.new(-26, 14, -12), Color = Color3.fromRGB(54, 42, 58), Material = Enum.Material.Concrete })
local p36 = makePart({ Name = "HallLamp", Size = Vector3.new(2.5, 0.5, 2.5), Position = Vector3.new(34, 22, 4), Color = Color3.fromRGB(215, 225, 215), Material = Enum.Material.Neon })
do local p36_l1 = Instance.new("SpotLight"); p36_l1.Name = "SpotLight"; p36_l1.Brightness = 4.2; p36_l1.Range = 52; p36_l1.Color = Color3.fromRGB(205, 220, 215); p36_l1.Shadows = true; p36_l1.Angle = 82; p36_l1.Face = Enum.NormalId.Bottom; p36_l1.Parent = p36 end
makePart({ Name = "WallEast", Size = Vector3.new(3, 28, 140), Position = Vector3.new(70, 14, 0), Color = Color3.fromRGB(48, 36, 52), Material = Enum.Material.Concrete })
local p38 = makePart({ Name = "HallLamp", Size = Vector3.new(2.5, 0.5, 2.5), Position = Vector3.new(0, 22, 20), Color = Color3.fromRGB(215, 225, 215), Material = Enum.Material.Neon })
do local p38_l1 = Instance.new("SpotLight"); p38_l1.Name = "SpotLight"; p38_l1.Brightness = 4.2; p38_l1.Range = 52; p38_l1.Color = Color3.fromRGB(205, 220, 215); p38_l1.Shadows = true; p38_l1.Angle = 82; p38_l1.Face = Enum.NormalId.Bottom; p38_l1.Parent = p38 end
makePart({ Name = "WallStripe", Size = Vector3.new(136, 2.2, 0.3), Position = Vector3.new(0, 5, 68.4), Color = Color3.fromRGB(78, 92, 34), Material = Enum.Material.Fabric })
makePart({ Name = "Ceiling", Size = Vector3.new(160, 2, 160), Position = Vector3.new(0, 28, 0), Color = Color3.fromRGB(16, 18, 20), Material = Enum.Material.Slate })
makePart({ Name = "StageStep", Size = Vector3.new(32, 0.75, 4), Position = Vector3.new(0, 0.38, -29.5), Color = Color3.fromRGB(36, 24, 38), Material = Enum.Material.WoodPlanks })
makePart({ Name = "Pillar_7", Size = Vector3.new(5, 28, 5), Position = Vector3.new(-46, 14, 38), Color = Color3.fromRGB(54, 42, 58), Material = Enum.Material.Concrete })
local p43 = makePart({ Name = "HallLamp", Size = Vector3.new(2.5, 0.5, 2.5), Position = Vector3.new(-34, 22, 4), Color = Color3.fromRGB(215, 225, 215), Material = Enum.Material.Neon })
do local p43_l1 = Instance.new("SpotLight"); p43_l1.Name = "SpotLight"; p43_l1.Brightness = 4.2; p43_l1.Range = 52; p43_l1.Color = Color3.fromRGB(205, 220, 215); p43_l1.Shadows = true; p43_l1.Angle = 82; p43_l1.Face = Enum.NormalId.Bottom; p43_l1.Parent = p43 end
makePart({ Name = "WallStripe", Size = Vector3.new(136, 2.2, 0.3), Position = Vector3.new(0, 5, -68.4), Color = Color3.fromRGB(78, 92, 34), Material = Enum.Material.Fabric })
local p45 = makePart({ Name = "VentLight", Size = Vector3.new(1.5, 0.5, 1.5), Position = Vector3.new(-50, 11.2, 2), Color = Color3.fromRGB(220, 35, 35), Material = Enum.Material.Neon })
do local p45_l1 = Instance.new("PointLight"); p45_l1.Name = "PointLight"; p45_l1.Brightness = 1.8; p45_l1.Range = 28; p45_l1.Color = Color3.fromRGB(220, 40, 40); p45_l1.Shadows = false; p45_l1.Parent = p45 end
makePart({ Name = "WallWest", Size = Vector3.new(3, 28, 140), Position = Vector3.new(-70, 14, 0), Color = Color3.fromRGB(48, 36, 52), Material = Enum.Material.Concrete })
makePart({ Name = "Pillar_8", Size = Vector3.new(5, 28, 5), Position = Vector3.new(46, 14, 38), Color = Color3.fromRGB(54, 42, 58), Material = Enum.Material.Concrete })
makePart({ Name = "VentWallRight", Size = Vector3.new(2, 12, 44), Position = Vector3.new(-42, 6, 2), Color = Color3.fromRGB(36, 40, 42), Material = Enum.Material.CorrodedMetal })
makePart({ Name = "WallSouth", Size = Vector3.new(140, 28, 3), Position = Vector3.new(0, 14, 70), Color = Color3.fromRGB(48, 36, 52), Material = Enum.Material.Concrete })
local p50 = makePart({ Name = "AmberRimBulb", Size = Vector3.new(1.5, 1.5, 1.5), Position = Vector3.new(16, 9, -35), Color = Color3.fromRGB(255, 150, 70), Material = Enum.Material.Neon, Transparency = 1 })
do local p50_l1 = Instance.new("PointLight"); p50_l1.Name = "PointLight"; p50_l1.Brightness = 3.2; p50_l1.Range = 45; p50_l1.Color = Color3.fromRGB(255, 145, 65); p50_l1.Shadows = true; p50_l1.Parent = p50 end
makePart({ Name = "Floor", Size = Vector3.new(160, 2, 160), Position = Vector3.new(0, -1, 0), Color = Color3.fromRGB(30, 34, 34), Material = Enum.Material.Concrete })
makePart({ Name = "StageBase", Size = Vector3.new(30, 1.5, 22), Position = Vector3.new(0, 0.75, -42), Color = Color3.fromRGB(42, 26, 46), Material = Enum.Material.WoodPlanks })
makePart({ Name = "Pillar_5", Size = Vector3.new(5, 28, 5), Position = Vector3.new(-46, 14, -36), Color = Color3.fromRGB(54, 42, 58), Material = Enum.Material.Concrete })
local p54 = makePart({ Name = "StageSpotFixture", Size = Vector3.new(3, 1, 3), Position = Vector3.new(0, 18, -35), Color = Color3.fromRGB(22, 22, 24), Material = Enum.Material.Metal })
do local p54_l1 = Instance.new("SpotLight"); p54_l1.Name = "SpotLight"; p54_l1.Brightness = 14; p54_l1.Range = 60; p54_l1.Color = Color3.fromRGB(245, 242, 224); p54_l1.Shadows = true; p54_l1.Angle = 76; p54_l1.Face = Enum.NormalId.Bottom; p54_l1.Parent = p54 end
local p55 = makePart({ Name = "HallLamp", Size = Vector3.new(2.5, 0.5, 2.5), Position = Vector3.new(0, 22, -6), Color = Color3.fromRGB(215, 225, 215), Material = Enum.Material.Neon })
do local p55_l1 = Instance.new("SpotLight"); p55_l1.Name = "SpotLight"; p55_l1.Brightness = 4.2; p55_l1.Range = 52; p55_l1.Color = Color3.fromRGB(205, 220, 215); p55_l1.Shadows = true; p55_l1.Angle = 82; p55_l1.Face = Enum.NormalId.Bottom; p55_l1.Parent = p55 end
makePart({ Name = "WallNorth", Size = Vector3.new(140, 28, 3), Position = Vector3.new(0, 14, -70), Color = Color3.fromRGB(48, 36, 52), Material = Enum.Material.Concrete })
makePart({ Name = "VentCeiling", Size = Vector3.new(18, 1.5, 44), Position = Vector3.new(-50, 12.2, 2), Color = Color3.fromRGB(30, 34, 36), Material = Enum.Material.DiamondPlate })
makePart({ Name = "Pillar_2", Size = Vector3.new(5, 28, 5), Position = Vector3.new(26, 14, -12), Color = Color3.fromRGB(54, 42, 58), Material = Enum.Material.Concrete })
local p59 = makePart({ Name = "VentSign", Size = Vector3.new(10, 2, 0.4), Position = Vector3.new(-50, 14.2, 24.2), Color = Color3.fromRGB(165, 40, 40), Material = Enum.Material.Metal })
do local sg = Instance.new("SurfaceGui"); sg.Face = Enum.NormalId.Front; sg.Parent = p59; local lbl = Instance.new("TextLabel"); lbl.Size = UDim2.fromScale(1, 1); lbl.BackgroundTransparency = 1; lbl.Text = "LOW VENT - CRAWL ZONE"; lbl.TextColor3 = Color3.fromRGB(255, 255, 255); lbl.TextScaled = true; lbl.Font = Enum.Font.Creepster; lbl.Parent = sg end
local p60 = makePart({ Name = "TealRimBulb", Size = Vector3.new(1.5, 1.5, 1.5), Position = Vector3.new(-16, 11, -35), Color = Color3.fromRGB(110, 195, 185), Material = Enum.Material.Neon, Transparency = 1 })
do local p60_l1 = Instance.new("PointLight"); p60_l1.Name = "PointLight"; p60_l1.Brightness = 3; p60_l1.Range = 45; p60_l1.Color = Color3.fromRGB(105, 185, 175); p60_l1.Shadows = true; p60_l1.Parent = p60 end
makePart({ Name = "Pillar_4", Size = Vector3.new(5, 28, 5), Position = Vector3.new(26, 14, 18), Color = Color3.fromRGB(54, 42, 58), Material = Enum.Material.Concrete })
makePart({ Name = "Pillar_3", Size = Vector3.new(5, 28, 5), Position = Vector3.new(-26, 14, 18), Color = Color3.fromRGB(54, 42, 58), Material = Enum.Material.Concrete })
makePart({ Name = "VentWallLeft", Size = Vector3.new(2, 12, 44), Position = Vector3.new(-58, 6, 2), Color = Color3.fromRGB(36, 40, 42), Material = Enum.Material.CorrodedMetal })
makePart({ Name = "Pillar_6", Size = Vector3.new(5, 28, 5), Position = Vector3.new(46, 14, -36), Color = Color3.fromRGB(54, 42, 58), Material = Enum.Material.Concrete })

arena.Parent = workspace

-- ============================================================================
-- 3. DINO PATROL WAYPOINTS
-- ============================================================================
local oldWps = workspace:FindFirstChild("DinoPatrolWaypoints")
if oldWps then oldWps:Destroy() end
local wps = Instance.new("Folder")
wps.Name = "DinoPatrolWaypoints"
do local w = Instance.new("Part"); w.Name = "WP_1"; w.Size = Vector3.new(2, 1, 2); w.Position = Vector3.new(0, 1, -24); w.Anchored = true; w.CanCollide = false; w.Transparency = 1; w.Parent = wps end
do local w = Instance.new("Part"); w.Name = "WP_2"; w.Size = Vector3.new(2, 1, 2); w.Position = Vector3.new(32, 1, -18); w.Anchored = true; w.CanCollide = false; w.Transparency = 1; w.Parent = wps end
do local w = Instance.new("Part"); w.Name = "WP_3"; w.Size = Vector3.new(2, 1, 2); w.Position = Vector3.new(34, 1, 24); w.Anchored = true; w.CanCollide = false; w.Transparency = 1; w.Parent = wps end
do local w = Instance.new("Part"); w.Name = "WP_4"; w.Size = Vector3.new(2, 1, 2); w.Position = Vector3.new(0, 1, 34); w.Anchored = true; w.CanCollide = false; w.Transparency = 1; w.Parent = wps end
do local w = Instance.new("Part"); w.Name = "WP_5"; w.Size = Vector3.new(2, 1, 2); w.Position = Vector3.new(-32, 1, 22); w.Anchored = true; w.CanCollide = false; w.Transparency = 1; w.Parent = wps end
do local w = Instance.new("Part"); w.Name = "WP_6"; w.Size = Vector3.new(2, 1, 2); w.Position = Vector3.new(-50, 1, 2); w.Anchored = true; w.CanCollide = false; w.Transparency = 1; w.Parent = wps end
do local w = Instance.new("Part"); w.Name = "WP_7"; w.Size = Vector3.new(2, 1, 2); w.Position = Vector3.new(-34, 1, -24); w.Anchored = true; w.CanCollide = false; w.Transparency = 1; w.Parent = wps end
wps.Parent = workspace

-- ============================================================================
-- 4. SPAWN LOCATION
-- ============================================================================
local spawnLoc = workspace:FindFirstChild("SpawnLocation") :: SpawnLocation?
if not spawnLoc then
	spawnLoc = Instance.new("SpawnLocation")
	spawnLoc.Name = "SpawnLocation"
	spawnLoc.Parent = workspace
end
spawnLoc.Size = Vector3.new(10, 1, 10)
spawnLoc.Position = Vector3.new(0, 0.5, 16)
spawnLoc.Anchored = true
spawnLoc.Transparency = 1
spawnLoc.CanCollide = false

-- ============================================================================
-- 5. STARTERPACK FLASHLIGHT TOOL (Add FlashlightToggle.client.luau inside)
-- ============================================================================
local oldFlash = StarterPack:FindFirstChild("Flashlight")
if oldFlash then oldFlash:Destroy() end
local tool = Instance.new("Tool")
tool.Name = "Flashlight"
tool.CanBeDropped = false
local handle = Instance.new("Part")
handle.Name = "Handle"
handle.Size = Vector3.new(0.45, 0.45, 1.4)
handle.Color = Color3.fromRGB(35, 38, 42)
handle.Material = Enum.Material.Metal
handle.Parent = tool
local lens = Instance.new("Part")
lens.Name = "Lens"
lens.Shape = Enum.PartType.Cylinder
lens.Size = Vector3.new(0.15, 0.52, 0.52)
lens.Color = Color3.fromRGB(255, 244, 214)
lens.Material = Enum.Material.Neon
lens.CanCollide = false
lens.CFrame = handle.CFrame * CFrame.new(0, 0, -0.75) * CFrame.Angles(0, math.rad(90), 0)
lens.Parent = tool
local weld = Instance.new("WeldConstraint")
weld.Part0 = handle
weld.Part1 = lens
weld.Parent = handle
local beam = Instance.new("SpotLight")
beam.Name = "FlashBeam"
beam.Face = Enum.NormalId.Front
beam.Brightness = 5.5
beam.Range = 55
beam.Angle = 44
beam.Color = Color3.fromRGB(255, 245, 224)
beam.Shadows = true
beam.Enabled = true
beam.Parent = handle
tool.Parent = StarterPack

print("[BuildHorrorArena] Barney (beta) Horror Arena rebuilt successfully (64 parts, 7 waypoints, Lighting, Flashlight).")
