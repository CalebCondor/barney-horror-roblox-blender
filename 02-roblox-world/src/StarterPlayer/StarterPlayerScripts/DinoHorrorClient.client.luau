--!strict
local ContentProvider = game:GetService("ContentProvider")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local DinoHorrorConfig = require(ReplicatedStorage:WaitForChild("DinoHorrorConfig"))

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local remotes = ReplicatedStorage:WaitForChild("DinoHorrorRemotes")
local ClientHorrorFX = remotes:WaitForChild("ClientHorrorFX") :: RemoteEvent
local FlashlightExpose = remotes:WaitForChild("FlashlightExpose") :: RemoteEvent
local PlayerGazeState = remotes:WaitForChild("PlayerGazeState") :: RemoteEvent
local DebugTriggerState = remotes:WaitForChild("DebugTriggerState") :: RemoteEvent
local PlayerSprintState = remotes:WaitForChild("PlayerSprintState") :: RemoteEvent
local TentacleStrugglePulse = remotes:WaitForChild("TentacleStrugglePulse") :: RemoteEvent

local colorCorrection = Lighting:FindFirstChildOfClass("ColorCorrectionEffect")
local horrorBlur = Lighting:FindFirstChild("HorrorBlur") :: BlurEffect?

-- ============================================================================
-- MODERN ROBLOX AUDIO API (2D KILL SEQUENCE SFX)
-- ============================================================================
local killAudioPlayer = Instance.new("AudioPlayer")
killAudioPlayer.Name = "KillSequenceAudioPlayer"
killAudioPlayer.Looping = false
killAudioPlayer.Volume = 1.25
killAudioPlayer.Parent = SoundService

local killAudioOutput = Instance.new("AudioDeviceOutput")
killAudioOutput.Name = "KillSequenceAudioOutput"
killAudioOutput.Parent = SoundService

local killAudioWire = Instance.new("Wire")
killAudioWire.Name = "KillSequenceAudioWire"
killAudioWire.SourceInstance = killAudioPlayer
killAudioWire.TargetInstance = killAudioOutput
killAudioWire.Parent = SoundService

task.spawn(function()
	local assetsToPreload = {}
	for _, cfg in pairs(DinoHorrorConfig.KillSounds) do
		local temp = Instance.new("AudioPlayer")
		temp.Asset = cfg.Id
		table.insert(assetsToPreload, temp)
	end
	pcall(function()
		ContentProvider:PreloadAsync(assetsToPreload)
	end)
	for _, temp in ipairs(assetsToPreload) do
		temp:Destroy()
	end
end)

local function playKillSound(killId: string?)
	if not killId then return end
	local cfg = DinoHorrorConfig.KillSounds[killId]
	if not cfg then return end
	killAudioPlayer:Stop()
	killAudioPlayer.Asset = cfg.Id
	killAudioPlayer.Volume = cfg.Volume
	killAudioPlayer.TimePosition = 0
	killAudioPlayer:Play()
end

local firstPerson = true
local function applyCameraMode()
	if firstPerson then
		player.CameraMode = Enum.CameraMode.LockFirstPerson
	else
		player.CameraMode = Enum.CameraMode.Classic
		player.CameraMinZoomDistance = 6
		player.CameraMaxZoomDistance = 16
	end
end
applyCameraMode()

-- ============================================================================
-- CLIENT-SIDE DRAMATIC HORROR KILL UNDER-LIGHT (Makes Barney Crystal Clear!)
-- ============================================================================
local killLightPart = Instance.new("Part")
killLightPart.Name = "ClientKillCamLight"
killLightPart.Size = Vector3.new(0.2, 0.2, 0.2)
killLightPart.Transparency = 1
killLightPart.Anchored = true
killLightPart.CanCollide = false
killLightPart.CanQuery = false
killLightPart.Parent = workspace

local killSpot = Instance.new("SpotLight")
killSpot.Face = Enum.NormalId.Front
killSpot.Color = Color3.fromRGB(255, 240, 224)
killSpot.Brightness = 11
killSpot.Range = 46
killSpot.Angle = 78
killSpot.Shadows = true
killSpot.Enabled = false
killSpot.Parent = killLightPart

-- ============================================================================
-- HELPER: REAL 4-EDGE TRANSPARENT-CENTER VIGNETTE (NEVER BLINDS THE CENTER!)
-- ============================================================================
local gui = Instance.new("ScreenGui")
gui.Name = "DinoHorrorOverlay"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")

local function createRealVignette(name: string, zIndex: number, edgeDepth: number): ({ Frame }, Color3)
	local edges: { Frame } = {}
	local defs = {
		{ pos = UDim2.new(0, 0, 0, 0),            size = UDim2.new(1, 0, edgeDepth, 0), rot = 90 },   -- Top
		{ pos = UDim2.new(0, 0, 1 - edgeDepth, 0),size = UDim2.new(1, 0, edgeDepth, 0), rot = -90 },  -- Bottom
		{ pos = UDim2.new(0, 0, 0, 0),            size = UDim2.new(edgeDepth, 0, 1, 0), rot = 0 },    -- Left
		{ pos = UDim2.new(1 - edgeDepth, 0, 0, 0),size = UDim2.new(edgeDepth, 0, 1, 0), rot = 180 },  -- Right
	}
	for i, d in ipairs(defs) do
		local f = Instance.new("Frame")
		f.Name = name .. "_" .. i
		f.Position = d.pos
		f.Size = d.size
		f.BackgroundColor3 = Color3.fromRGB(125, 8, 18)
		f.BackgroundTransparency = 1
		f.BorderSizePixel = 0
		f.ZIndex = zIndex
		f.Parent = gui
		local grad = Instance.new("UIGradient")
		grad.Rotation = d.rot
		grad.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0.0, 0.0),
			NumberSequenceKeypoint.new(0.45, 0.65),
			NumberSequenceKeypoint.new(1.0, 1.0),
		})
		grad.Parent = f
		table.insert(edges, f)
	end
	return edges, Color3.fromRGB(125, 8, 18)
end

local terrorEdges = createRealVignette("TerrorVignette", 2, 0.24)
local hitEdges = createRealVignette("HitVignette", 4, 0.26)

local function setEdges(edges: { Frame }, transparency: number, col: Color3?)
	for _, f in ipairs(edges) do
		f.BackgroundTransparency = transparency
		if col then f.BackgroundColor3 = col end
	end
end

local function tweenEdges(edges: { Frame }, dur: number, targetTrans: number)
	for _, f in ipairs(edges) do
		TweenService:Create(f, TweenInfo.new(dur), { BackgroundTransparency = targetTrans }):Play()
	end
end

-- 1. Subtle Dark Saliva Droplets on outer edges of lens (keeps center clear!)
local lensDrops = Instance.new("Frame")
lensDrops.Size = UDim2.fromScale(1, 1); lensDrops.BackgroundTransparency = 1; lensDrops.Visible = false; lensDrops.ZIndex = 5; lensDrops.Parent = gui
for _, dc in ipairs({
	{ 0.09, 0.14, 22, 54 }, { 0.87, 0.18, 20, 60 },
	{ 0.12, 0.72, 24, 52 }, { 0.84, 0.68, 26, 62 },
}) do
	local d = Instance.new("Frame")
	d.Position = UDim2.fromScale(dc[1], dc[2]); d.Size = UDim2.fromOffset(dc[3], dc[4])
	d.BackgroundColor3 = Color3.fromRGB(28, 6, 36); d.BackgroundTransparency = 0.35; d.BorderSizePixel = 0; d.Parent = lensDrops
	Instance.new("UICorner", d).CornerRadius = UDim.new(1, 0)
end

-- 2. Closing Jagged Teeth Clamp (Kill #1 ClassicDevour — hidden until exact bite!)
local upperJawUI = Instance.new("Frame")
upperJawUI.Size = UDim2.new(1, 0, 0.56, 0); upperJawUI.Position = UDim2.new(0, 0, -0.62, 0)
upperJawUI.BackgroundColor3 = Color3.fromRGB(6, 2, 8); upperJawUI.Visible = false; upperJawUI.BorderSizePixel = 0; upperJawUI.ZIndex = 8; upperJawUI.Parent = gui

local lowerJawUI = Instance.new("Frame")
lowerJawUI.Size = UDim2.new(1, 0, 0.56, 0); lowerJawUI.Position = UDim2.new(0, 0, 1.06, 0)
lowerJawUI.BackgroundColor3 = Color3.fromRGB(6, 2, 8); lowerJawUI.Visible = false; lowerJawUI.BorderSizePixel = 0; lowerJawUI.ZIndex = 8; lowerJawUI.Parent = gui

for i = 0, 9 do
	local xFrac = i * 0.10 + 0.02
	local ut = Instance.new("Frame")
	ut.Size = UDim2.new(0.06, 0, 0.24, 0); ut.Position = UDim2.new(xFrac, 0, 0.90, 0); ut.Rotation = 45
	ut.BackgroundColor3 = Color3.fromRGB(165, 148, 102); ut.BorderSizePixel = 0; ut.ZIndex = 8; ut.Parent = upperJawUI
	local lt = Instance.new("Frame")
	lt.Size = UDim2.new(0.06, 0, 0.24, 0); lt.Position = UDim2.new(xFrac + 0.02, 0, -0.12, 0); lt.Rotation = 45
	lt.BackgroundColor3 = Color3.fromRGB(165, 148, 102); lt.BorderSizePixel = 0; lt.ZIndex = 8; lt.Parent = lowerJawUI
end

-- 3. SHATTERED CAMERA LENS OVERLAY (Kill #3 StompCrush!)
local shatterUI = Instance.new("Frame")
shatterUI.Size = UDim2.fromScale(1, 1); shatterUI.BackgroundTransparency = 1; shatterUI.Visible = false; shatterUI.ZIndex = 11; shatterUI.Parent = gui
for i = 1, 14 do
	local crack = Instance.new("Frame")
	crack.AnchorPoint = Vector2.new(0.5, 0.5); crack.Position = UDim2.fromScale(0.5, 0.5)
	crack.Size = UDim2.new(1.3, 0, 0, if i % 3 == 0 then 5 else 2); crack.Rotation = i * 26 + math.random(-6, 6)
	crack.BackgroundColor3 = if i % 4 == 0 then Color3.fromRGB(220, 45, 45) else Color3.fromRGB(235, 240, 245)
	crack.BackgroundTransparency = 0.22; crack.BorderSizePixel = 0; crack.ZIndex = 11; crack.Parent = shatterUI
end

-- 4. 3 DIAGONAL CRIMSON CLAW-SLASH GASHES (Kill #4 SlashDrag!)
local clawSlashUI = Instance.new("Frame")
clawSlashUI.Size = UDim2.fromScale(1, 1); clawSlashUI.BackgroundTransparency = 1; clawSlashUI.Visible = false; clawSlashUI.ZIndex = 11; clawSlashUI.Parent = gui
for i = -1, 1 do
	local slash = Instance.new("Frame")
	slash.AnchorPoint = Vector2.new(0.5, 0.5); slash.Position = UDim2.fromScale(0.5 + i * 0.11, 0.5 + i * 0.08)
	slash.Size = UDim2.new(1.25, 0, 0, 20 - math.abs(i) * 4); slash.Rotation = -36
	slash.BackgroundColor3 = Color3.fromRGB(190, 12, 22); slash.BackgroundTransparency = 0.15; slash.BorderSizePixel = 0; slash.ZIndex = 11; slash.Parent = clawSlashUI
	Instance.new("UICorner", slash).CornerRadius = UDim.new(1, 0)
end

-- 5. CLOSING THROAT IRIS BORDERS (Kill #6 SpiderSwallow!)
local irisBorders: { Frame } = {}
for _, ic in ipairs({
	{ size = UDim2.new(1, 0, 0, 0), pos = UDim2.new(0, 0, 0, 0), anchor = Vector2.new(0, 0) },
	{ size = UDim2.new(1, 0, 0, 0), pos = UDim2.new(0, 0, 1, 0), anchor = Vector2.new(0, 1) },
	{ size = UDim2.new(0, 0, 1, 0), pos = UDim2.new(0, 0, 0, 0), anchor = Vector2.new(0, 0) },
	{ size = UDim2.new(0, 0, 1, 0), pos = UDim2.new(1, 0, 0, 0), anchor = Vector2.new(1, 0) },
}) do
	local f = Instance.new("Frame")
	f.AnchorPoint = ic.anchor; f.Position = ic.pos; f.Size = ic.size
	f.BackgroundColor3 = Color3.fromRGB(16, 2, 8); f.BorderSizePixel = 0; f.ZIndex = 9; f.Visible = false; f.Parent = gui
	table.insert(irisBorders, f)
end

-- 6. ANIMATED VHS DEATH SCREEN (WITH CLEAN TEXT FADE-OUT!)
local vhsFrame = Instance.new("Frame")
vhsFrame.Size = UDim2.fromScale(1, 1); vhsFrame.BackgroundColor3 = Color3.fromRGB(4, 3, 6)
vhsFrame.BackgroundTransparency = 1; vhsFrame.Visible = false; vhsFrame.BorderSizePixel = 0; vhsFrame.ZIndex = 12; vhsFrame.Parent = gui

local vhsBars: { Frame } = {}
for i = 1, 7 do
	local bar = Instance.new("Frame")
	bar.Size = UDim2.new(1, 0, 0, math.random(3, 18)); bar.Position = UDim2.fromScale(0, i * 0.13)
	bar.BackgroundColor3 = Color3.fromRGB(190, 185, 200); bar.BackgroundTransparency = 0.82; bar.BorderSizePixel = 0; bar.ZIndex = 13; bar.Parent = vhsFrame
	table.insert(vhsBars, bar)
end

local vhsRecLabel = Instance.new("TextLabel")
vhsRecLabel.Size = UDim2.fromOffset(420, 32); vhsRecLabel.Position = UDim2.fromOffset(34, 34)
vhsRecLabel.BackgroundTransparency = 1; vhsRecLabel.Text = "● REC   CAM-04   00:00:00"
vhsRecLabel.TextColor3 = Color3.fromRGB(220, 40, 45); vhsRecLabel.Font = Enum.Font.Code
vhsRecLabel.TextSize = 22; vhsRecLabel.TextXAlignment = Enum.TextXAlignment.Left; vhsRecLabel.ZIndex = 14; vhsRecLabel.Parent = vhsFrame

local vhsCenterText = Instance.new("TextLabel")
vhsCenterText.Size = UDim2.fromScale(1, 0.28); vhsCenterText.Position = UDim2.fromScale(0, 0.36)
vhsCenterText.BackgroundTransparency = 1; vhsCenterText.Text = "SIGNAL LOST\nPLAYTIME ENDED"
vhsCenterText.TextColor3 = Color3.fromRGB(195, 28, 38); vhsCenterText.Font = Enum.Font.Creepster
vhsCenterText.TextSize = 68; vhsCenterText.ZIndex = 14; vhsCenterText.Parent = vhsFrame

-- [E] Struggle Bar UI
local struggleBox = Instance.new("Frame")
struggleBox.Size = UDim2.fromOffset(380, 62); struggleBox.Position = UDim2.new(0.5, -190, 0.74, 0)
struggleBox.BackgroundColor3 = Color3.fromRGB(22, 6, 26); struggleBox.BackgroundTransparency = 0.15
struggleBox.Visible = false; struggleBox.ZIndex = 9; struggleBox.Parent = gui
Instance.new("UICorner", struggleBox).CornerRadius = UDim.new(0, 10)
local struggleTitle = Instance.new("TextLabel")
struggleTitle.Size = UDim2.new(1, 0, 0, 28); struggleTitle.Position = UDim2.fromOffset(0, 4)
struggleTitle.BackgroundTransparency = 1; struggleTitle.Text = "MASH [E] OR CLICK TO BREAK FREE!"
struggleTitle.TextColor3 = Color3.fromRGB(255, 230, 110); struggleTitle.Font = Enum.Font.Oswald; struggleTitle.TextSize = 22; struggleTitle.ZIndex = 10; struggleTitle.Parent = struggleBox
local struggleBarBg = Instance.new("Frame")
struggleBarBg.Size = UDim2.new(0.9, 0, 0, 14); struggleBarBg.Position = UDim2.new(0.05, 0, 0, 38)
struggleBarBg.BackgroundColor3 = Color3.fromRGB(45, 20, 50); struggleBarBg.BorderSizePixel = 0; struggleBarBg.ZIndex = 10; struggleBarBg.Parent = struggleBox
Instance.new("UICorner", struggleBarBg).CornerRadius = UDim.new(1, 0)
local struggleFill = Instance.new("Frame")
struggleFill.Size = UDim2.fromScale(0, 1); struggleFill.BackgroundColor3 = Color3.fromRGB(220, 60, 255); struggleFill.BorderSizePixel = 0; struggleFill.ZIndex = 11; struggleFill.Parent = struggleBarBg
Instance.new("UICorner", struggleFill).CornerRadius = UDim.new(1, 0)

-- Stamina Bar
local stamBg = Instance.new("Frame")
stamBg.Size = UDim2.fromOffset(260, 12); stamBg.Position = UDim2.new(0.5, -130, 1, -44)
stamBg.BackgroundColor3 = Color3.fromRGB(18, 18, 22); stamBg.BackgroundTransparency = 0.25; stamBg.BorderSizePixel = 0; stamBg.Parent = gui
Instance.new("UICorner", stamBg).CornerRadius = UDim.new(1, 0)
local stamFill = Instance.new("Frame")
stamFill.Size = UDim2.fromScale(1, 1); stamFill.BackgroundColor3 = Color3.fromRGB(190, 215, 90); stamFill.BorderSizePixel = 0; stamFill.Parent = stamBg
Instance.new("UICorner", stamFill).CornerRadius = UDim.new(1, 0)
local stamLabel = Instance.new("TextLabel")
stamLabel.Size = UDim2.fromOffset(260, 18); stamLabel.Position = UDim2.new(0.5, -130, 1, -64)
stamLabel.BackgroundTransparency = 1; stamLabel.Text = "STAMINA  [SHIFT TO SPRINT]"
stamLabel.TextColor3 = Color3.fromRGB(210, 215, 200); stamLabel.Font = Enum.Font.Code; stamLabel.TextSize = 12; stamLabel.Parent = gui

-- Compact Top-Left HUD (automatically hides during KillSequence for pure cinema!)
local hud = Instance.new("TextLabel")
hud.Size = UDim2.fromOffset(465, 160); hud.Position = UDim2.fromOffset(16, 48)
hud.BackgroundColor3 = Color3.fromRGB(12, 10, 16); hud.BackgroundTransparency = 0.42
hud.TextColor3 = Color3.fromRGB(228, 224, 238); hud.Font = Enum.Font.Code; hud.TextSize = 13
hud.TextXAlignment = Enum.TextXAlignment.Left; hud.TextYAlignment = Enum.TextYAlignment.Top; hud.Parent = gui
Instance.new("UICorner", hud).CornerRadius = UDim.new(0, 8)

-- ============================================================================
-- HELPER: HIDE LOCAL CHARACTER DURING KILLS SO BODY/HATS NEVER BLOCK CAMERA!
-- ============================================================================
local function setLocalCharHidden(hidden: boolean)
	local char = player.Character
	if not char then return end
	local mod = if hidden then 1 else 0
	for _, d in ipairs(char:GetDescendants()) do
		if d:IsA("BasePart") then
			d.LocalTransparencyModifier = mod
		elseif d:IsA("Decal") then
			d.Transparency = if hidden then 1 else 0
		end
	end
end

-- ============================================================================
-- INPUT & HOTKEYS
-- ============================================================================
local stamina = 1.0
local wantsSprint = false
local sprintingActive = false
local lowStaminaReported = false
local exhaustedUntil = 0
local isFloorDragged = false
local floorDragHead: BasePart? = nil

UserInputService.InputBegan:Connect(function(input, gp)
	if isFloorDragged and (input.KeyCode == Enum.KeyCode.E or input.UserInputType == Enum.UserInputType.MouseButton1) then
		TentacleStrugglePulse:FireServer()
		struggleBox.Position = UDim2.new(0.5, -190 + math.random(-8, 8), 0.74, math.random(-5, 5))
		return
	end
	if gp then return end
	local kc = input.KeyCode
	if kc == Enum.KeyCode.LeftShift then wantsSprint = true
	elseif kc == Enum.KeyCode.V then firstPerson = not firstPerson; applyCameraMode()
	elseif kc == Enum.KeyCode.J then DebugTriggerState:FireServer("Kill1_ClassicDevour")
	elseif kc == Enum.KeyCode.H then DebugTriggerState:FireServer("Kill2_BellyHug")
	elseif kc == Enum.KeyCode.B then DebugTriggerState:FireServer("Kill3_StompCrush")
	elseif kc == Enum.KeyCode.N then DebugTriggerState:FireServer("Kill4_SlashDrag")
	elseif kc == Enum.KeyCode.K then DebugTriggerState:FireServer("Kill5_PuppetTwist")
	elseif kc == Enum.KeyCode.M then DebugTriggerState:FireServer("Kill6_SpiderSwallow")
	elseif kc == Enum.KeyCode.T then DebugTriggerState:FireServer("TentacleGrab")
	elseif kc == Enum.KeyCode.F then DebugTriggerState:FireServer("FriendlyStatue")
	elseif kc == Enum.KeyCode.C then DebugTriggerState:FireServer("ClawSwipe")
	elseif kc == Enum.KeyCode.R then DebugTriggerState:FireServer("StunRecoil")
	elseif kc == Enum.KeyCode.P then DebugTriggerState:FireServer("ToggleFreeze")
	end
end)

UserInputService.InputEnded:Connect(function(input)
	if input.KeyCode == Enum.KeyCode.LeftShift then wantsSprint = false end
end)

-- ============================================================================
-- RECESSED INNER THROAT SHADOW + GLOW (Uses Barney's REAL FaceControls.JawDrop!)
-- ============================================================================
local mawFolder: Folder? = nil
local mawThroatVoid: Part? = nil
local mawInnerLight: PointLight? = nil

local function ensureProceduralMaw()
	if mawFolder and mawFolder.Parent then return end
	local old = workspace:FindFirstChild("BarneyProceduralMaw")
	if old then old:Destroy() end

	local folder = Instance.new("Folder")
	folder.Name = "BarneyProceduralMaw"
	folder.Parent = workspace
	mawFolder = folder

	local voidPart = Instance.new("Part")
	voidPart.Name = "ThroatVoid"
	voidPart.Shape = Enum.PartType.Ball
	voidPart.Color = Color3.fromRGB(8, 2, 12)
	voidPart.Material = Enum.Material.SmoothPlastic
	voidPart.Anchored = true
	voidPart.CanCollide = false
	voidPart.CanQuery = false
	voidPart.CastShadow = false
	voidPart.Transparency = 1
	voidPart.Parent = folder
	mawThroatVoid = voidPart

	local pl = Instance.new("PointLight")
	pl.Name = "MawInnerLight"
	pl.Color = Color3.fromRGB(185, 18, 62)
	pl.Brightness = 0
	pl.Range = 14
	pl.Enabled = false
	pl.Parent = voidPart
	mawInnerLight = pl
end

local function updateProceduralMaw(head: BasePart?, jawOpen: number, now: number)
	if not head or not head.Parent or jawOpen <= 0.12 then
		if mawThroatVoid then mawThroatVoid.Transparency = 1 end
		if mawInnerLight then mawInnerLight.Enabled = false; mawInnerLight.Brightness = 0 end
		return
	end

	ensureProceduralMaw()
	local j = math.clamp(jawOpen, 0, 1.0)
	local hcf = head.CFrame
	local pulse = 1 + (if j > 0.35 then math.sin(now * 24) * 0.15 else 0)

	-- Small dark interior shadow strictly recessed behind Barney's real sculpted teeth
	if mawThroatVoid then
		mawThroatVoid.Size = Vector3.new(2.20, 0.25 + 1.35 * j, 0.95)
		mawThroatVoid.CFrame = hcf * CFrame.new(0, -1.78 - 0.15 * j, -1.62)
		mawThroatVoid.Transparency = 0
	end

	if mawInnerLight then
		mawInnerLight.Enabled = true
		mawInnerLight.Brightness = (3.5 * j) * pulse
	end
end

-- ============================================================================
-- ADDITIVE FACIAL JAW & NECK TWITCH OVERLAY PER KILL VARIANT
-- ============================================================================
local cachedDino: Model? = nil
local cachedNeck: any = nil
local cachedFace: FaceControls? = nil
local activeKillId: string? = nil
local killStart = 0
local killImpacted = false
local clientJawOpen = 0

RunService.Stepped:Connect(function()
	local dino = workspace:FindFirstChild("PurpleDinoMascot")
	if not (dino and dino:IsA("Model")) then
		clientJawOpen = 0
		updateProceduralMaw(nil, 0, os.clock())
		return
	end
	if dino ~= cachedDino then
		cachedDino = dino
		cachedFace = dino:FindFirstChildWhichIsA("FaceControls", true)
		cachedNeck = nil
		for _, d in ipairs(dino:GetDescendants()) do
			if (d:IsA("AnimationConstraint") or d:IsA("Motor6D")) and d.Name == "Neck" then cachedNeck = d; break end
		end
	end

	local st = (dino:GetAttribute("DinoState") :: string?) or "Idle"
	local variant = (dino:GetAttribute("KillVariant") :: string?) or "ClassicDevour"
	local now = os.clock()
	local serverEntered = (dino:GetAttribute("StateEnteredAt") :: number?) or workspace:GetServerTimeNow()
	local el = if (st == "KillSequence" and activeKillId ~= nil)
		then (now - killStart)
		else math.max(0, workspace:GetServerTimeNow() - serverEntered)

	local jaw = 0.0
	local procJaw = 0.0
	local neckOffset: CFrame? = nil

	if st == "Idle" then
		jaw = 0.2
		local cyc = now % 4.0
		if cyc > 2.2 and cyc < 2.55 then
			neckOffset = CFrame.Angles(math.rad(-8), math.rad(14), math.rad(45 + math.sin(now * 65) * 4))
			jaw = 0.65
		end
	elseif st == "Chase" then
		jaw = 0.68 + 0.32 * math.abs(math.sin(now * 14))
		neckOffset = CFrame.Angles(0, 0, math.rad(math.sin(now * 24) * 5))
	elseif st == "TentacleGrab" then
		jaw = 1.0
		procJaw = 0.55
	elseif st == "KillSequence" then
		if variant == "ClassicDevour" then
			if killImpacted or el >= 3.32 then
				jaw = 0.0
				procJaw = 0.0
			elseif el < 0.50 then
				jaw = 0.0
				procJaw = 0.0
			elseif el < 0.95 then
				-- Act 2: Crisp 38° head tilt freeze (mouth closed!)
				local tiltU = math.clamp((el - 0.50) / 0.14, 0, 1)
				neckOffset = CFrame.Angles(math.rad(-6 * tiltU), 0, math.rad(38 * tiltU))
				jaw = 0.0
				procJaw = 0.0
			elseif el < 1.32 then
				-- Act 3a: Jaw Dislocation Jerk #1 (0.0 -> 0.48 in 0.10s!)
				local ju = math.clamp((el - 0.95) / 0.10, 0, 1)
				local eased = 1 - (1 - ju) * (1 - ju)
				procJaw = 0.48 * eased + math.sin(now * 55) * 0.03 * ju
				jaw = procJaw
				neckOffset = CFrame.Angles(math.rad(-8), 0, math.rad(38 + math.sin(now * 48) * 3))
			elseif el < 1.78 then
				-- Act 3b: Jaw Dislocation Jerk #2 (0.48 -> 1.00 in 0.12s!)
				local ju = math.clamp((el - 1.32) / 0.12, 0, 1)
				local eased = 1 - (1 - ju) * (1 - ju)
				procJaw = 0.48 + 0.52 * eased + math.sin(now * 65) * 0.04 * ju
				jaw = math.min(1, procJaw)
				neckOffset = CFrame.Angles(math.rad(-14 - 4 * ju), 0, math.rad(38 * (1 - ju) + math.sin(now * 42) * 8))
			else
				-- Acts 4 & 5: Wide open maw pulsing while 6 tentacles erupt and camera dolly-zooms!
				procJaw = 1.0 + math.sin(now * 28) * 0.05
				jaw = 1.0
				neckOffset = CFrame.Angles(math.rad(-12), 0, math.rad(math.sin(now * 36) * 9))
			end
		elseif variant == "BellyHug" then
			neckOffset = CFrame.Angles(math.rad(12), 0, math.rad(math.sin(now * 6) * 20))
			jaw = 0.32 + 0.15 * math.abs(math.sin(now * 10))
		elseif variant == "StompCrush" then
			neckOffset = CFrame.Angles(math.rad(35), 0, math.rad(-48))
			jaw = 0.70
		elseif variant == "PuppetTwist" then
			if el < 1.40 then neckOffset = CFrame.Angles(0, 0, math.rad(math.sin(now * 28) * 16)); jaw = 0.25
			else neckOffset = CFrame.Angles(0, 0, math.rad(15)); jaw = 0.12 end
		elseif variant == "SpiderSwallow" then
			jaw = if el < 0.90 then 0.55 else 1.0
			procJaw = if el < 0.90 then 0.40 else 1.0
			neckOffset = CFrame.Angles(math.rad(25), 0, math.rad(math.sin(now * 12) * 5))
		end
	elseif st == "StatueBreak" then
		neckOffset = CFrame.Angles(math.rad(10), math.rad(12), math.rad(52 + math.sin(now * 70) * 6))
		jaw = 0.9
	elseif st == "StunRecoil" then
		jaw = 1.0
	end

	clientJawOpen = procJaw
	if cachedNeck and neckOffset then cachedNeck.Transform = neckOffset * cachedNeck.Transform end
	if cachedFace then cachedFace.JawDrop = jaw; cachedFace.EyesLookDown = 0; cachedFace.EyesLookUp = 0 end
end)

-- ============================================================================
-- 6 CALIBRATED NON-CLIPPING VICTIM-POV CAMERAS (MATCHED TO 3.15x GIANT RIG!)
-- ============================================================================
local shakeIntensity = 0
local killParts: { head: BasePart?, torso: BasePart?, rightFoot: BasePart?, root: BasePart? } = {}
local vhsActive = false
local bobTime = 0

local function hideAllKillOverlays()
	lensDrops.Visible = false
	upperJawUI.Visible = false
	lowerJawUI.Visible = false
	shatterUI.Visible = false
	clawSlashUI.Visible = false
	for _, f in ipairs(irisBorders) do f.Visible = false end
	if horrorBlur then horrorBlur.Size = 0 end
	killSpot.Enabled = false
	hud.Visible = true
	stamBg.Visible = true
	stamLabel.Visible = true
end

RunService.RenderStepped:Connect(function(dt)
	if not camera then return end

	if vhsActive and vhsFrame.Visible then
		for _, bar in ipairs(vhsBars) do
			bar.Position = UDim2.fromScale(0, math.random())
			bar.Size = UDim2.new(1, 0, 0, math.random(2, 24))
			bar.BackgroundTransparency = 0.72 + math.random() * 0.24
		end
		vhsCenterText.Position = UDim2.new(0, math.random(-4, 4), 0.36, math.random(-3, 3))
	end

	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local moving = hum ~= nil and hum.MoveDirection.Magnitude > 0.1
	local canSprint = wantsSprint and moving and not isFloorDragged and activeKillId == nil and os.clock() > exhaustedUntil and stamina > 0.02
	if canSprint then
		stamina = math.max(0, stamina - dt * 0.22)
		if stamina <= 0.01 then exhaustedUntil = os.clock() + 1.6; canSprint = false end
	else
		stamina = math.min(1, stamina + dt * 0.16)
	end
	local isLowStam = stamina < 0.15
	if canSprint ~= sprintingActive or isLowStam ~= lowStaminaReported then
		sprintingActive = canSprint; lowStaminaReported = isLowStam
		PlayerSprintState:FireServer(canSprint, isLowStam)
	end
	stamFill.Size = UDim2.fromScale(stamina, 1)
	stamFill.BackgroundColor3 = if stamina < 0.25 then Color3.fromRGB(220, 65, 55) else Color3.fromRGB(190, 215, 90)

	if colorCorrection then
		local lowHP = hum ~= nil and hum.Health > 0 and hum.Health <= 48
		local targetSat = if (lowHP or isFloorDragged or activeKillId ~= nil) then -0.58 else -0.12
		colorCorrection.Saturation += (targetSat - colorCorrection.Saturation) * math.min(1, dt * 4)
	end

	-- ========================================================================
	-- ACTIVE KILL CAMERA (ZERO CLIPPING — CALIBRATED TO EXACT 3.15x PART SIZES!)
	-- ========================================================================
	local dinoForCam = workspace:FindFirstChild("PurpleDinoMascot")
	if dinoForCam then
		local forcedMode = dinoForCam:GetAttribute("TestCamMode")
		if forcedMode == "1st" and not firstPerson then firstPerson = true; applyCameraMode()
		elseif forcedMode == "3rd" and firstPerson then firstPerson = false; applyCameraMode() end
		local headForMaw = dinoForCam:FindFirstChild("Head") :: BasePart?
		updateProceduralMaw(headForMaw, clientJawOpen, os.clock())
	else
		updateProceduralMaw(nil, 0, os.clock())
	end

	if activeKillId and killParts.head and killParts.head.Parent and killParts.root and killParts.root.Parent then
		-- In 1st Person: hide local player body so nothing blocks lens.
		-- In 3rd Person: keep local player VISIBLE so you watch the giant monster kill your avatar cinematically!
		setLocalCharHidden(firstPerson)
		hud.Visible = false; stamBg.Visible = false; stamLabel.Visible = false
		local el = os.clock() - killStart
		camera.CameraType = Enum.CameraType.Scriptable

		local h = killParts.head :: BasePart
		local t = (killParts.torso or killParts.root) :: BasePart
		local rf = (killParts.rightFoot or killParts.root) :: BasePart
		local r = killParts.root :: BasePart

		local flatFwd = Vector3.new(r.CFrame.LookVector.X, 0, r.CFrame.LookVector.Z)
		local fwd = if flatFwd.Magnitude > 0.01 then flatFwd.Unit else Vector3.new(0, 0, 1)
		local right = fwd:Cross(Vector3.new(0, 1, 0)).Unit
		local trueFloorY = math.max(1.2, rf.Position.Y - rf.Size.Y * 0.5 + 0.9)

		-- CINEMATIC 3RD-PERSON HORROR KILL CAMERA (True 72-deg side-profile wide angle showing BOTH 14-stud Monster & Victim!)
		if not firstPerson then
			local pRoot = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
			local midPoint = if pRoot then t.Position:Lerp(pRoot.Position, 0.45) else (t.Position + fwd * 3.5)
			local orbitAng = el * 0.14
			local sideSign = if (activeKillId == "StompCrush" or activeKillId == "SlashDrag") then -1 else 1
			local camDist = if activeKillId == "PuppetTwist" then 26 else 23.5
			local camHeight = if (activeKillId == "StompCrush" or activeKillId == "SpiderSwallow") then trueFloorY + 4.5 else trueFloorY + 7.8
			-- 1.22 rad (~70 deg) true side-3/4 profile so tentacles arch ACROSS the frame between Monster and Victim!
			local dirXZ = (fwd * math.cos(1.22 + orbitAng) + right * (sideSign * math.sin(1.22 + orbitAng))).Unit
			local aimPt = Vector3.new(midPoint.X, trueFloorY + 7.2, midPoint.Z)
			local cPos = Vector3.new(midPoint.X + dirXZ.X * camDist, camHeight, midPoint.Z + dirXZ.Z * camDist)
			-- Wall/pillar raycast guard so 3rd-person camera NEVER clips behind pillars or walls!
			local rp = RaycastParams.new()
			rp.FilterType = Enum.RaycastFilterType.Exclude
			rp.FilterDescendantsInstances = { dinoForCam :: Instance, char :: Instance }
			local hit = workspace:Raycast(aimPt, cPos - aimPt, rp)
			if hit then cPos = hit.Position - (cPos - aimPt).Unit * 1.4 end
			local jMag = if el > 1.7 then 0.14 else 0.04
			local jit = Vector3.new((math.random() - 0.5) * jMag, (math.random() - 0.5) * jMag, (math.random() - 0.5) * jMag)
			camera.CFrame = CFrame.lookAt(cPos + jit, aimPt) * CFrame.Angles(0, 0, math.rad(math.sin(el * 2.0) * 3))
			camera.FieldOfView = 68
			killLightPart.CFrame = CFrame.lookAt(cPos + Vector3.new(0, 3.0, 0), aimPt)
			killSpot.Brightness = 14
			killSpot.Range = 60
			killSpot.Enabled = true
			return
		end

		local camPos, lookAt = h.Position + fwd * 10, h.Position
		local fov, rollDeg, jitterMag = 64, 0, 0.08

		if activeKillId == "ClassicDevour" then
			-- #1 EL FESTIN: Smooth lift -> 0.45s uncanny 38° freeze -> 2-jerk jaw rip open -> 6 mouth tentacles -> dolly-zoom rush!
			if el < 0.50 then
				local u = el / 0.50
				local eased = 1 - (1 - u) * (1 - u)
				lookAt = h.Position + Vector3.new(0, -0.5, 0)
				camPos = h.Position + fwd * (12.8 - 2.2 * eased) + Vector3.new(0, -4.2 + 3.5 * eased, 0)
				fov = 72 - 16 * eased; jitterMag = 0.22; rollDeg = math.sin(el * 36) * 7 * (1 - eased * 0.5)
			elseif el < 0.95 then
				-- Dead-still uncanny freeze so the 38° head tilt hits hard!
				lookAt = h.Position + Vector3.new(0, -0.5, 0)
				camPos = h.Position + fwd * 10.6 + Vector3.new(0, -0.7, 0)
				fov = 54; jitterMag = 0.015; rollDeg = -7
			elseif el < 1.78 then
				-- Aim straight at the mouth as the 3D jaw dislocates open in 2 sharp recoil jerks!
				local u = (el - 0.95) / 0.83
				local jerkRecoil = 0
				if el < 1.07 then jerkRecoil = (1 - (el - 0.95) / 0.12) * 0.55
				elseif el >= 1.32 and el < 1.46 then jerkRecoil = (1 - (el - 1.32) / 0.14) * 0.85 end
				lookAt = h.Position + Vector3.new(0, -1.1, 0)
				camPos = h.Position + fwd * (10.4 - 0.8 * u + jerkRecoil) + Vector3.new(0, -0.8, 0)
				fov = 56 + 2 * u + jerkRecoil * 6
				jitterMag = 0.10 + jerkRecoil * 0.28
				rollDeg = math.sin(el * 28) * (3 + jerkRecoil * 10)
			elseif el < 2.65 then
				-- 6 Bézier tentacles burst out of the gaping glowing throat and wrap the lens edges!
				local u = (el - 1.78) / 0.87
				lookAt = h.Position + Vector3.new(0, -1.15, 0)
				camPos = h.Position + fwd * (9.6 - 1.2 * u) + Vector3.new(0, -0.85, 0)
				fov = 58 + 10 * u; jitterMag = 0.18 + 0.08 * u; rollDeg = math.sin(el * 18) * 7
			else
				-- Dramatic Vertigo dolly-zoom rushing straight into the open glowing maw!
				local u = math.clamp((el - 2.65) / 0.67, 0, 1)
				local eased = u * u
				lookAt = h.Position + Vector3.new(0, -1.25, 0)
				camPos = h.Position + fwd * (8.4 * (1 - eased) + 4.9 * eased) + Vector3.new(0, -0.9, 0)
				fov = 68 + 30 * u; jitterMag = 0.32; rollDeg = (math.random() - 0.5) * 16
			end

		elseif activeKillId == "BellyHug" then
			-- #2 EL ABRAZO TRITURADOR: Crushed against stitched green belly -> pulled back to see BELLY RIP & TENTACLES!
			lookAt = t.Position + Vector3.new(0, -0.4, 0)
			if el < 1.65 then
				local u = math.min(1, el / 0.55)
				-- Stops at 5.8 studs (cleanly outside 3.8-stud torso depth so you SEE the green moldy belly & arms!)
				camPos = t.Position + fwd * (9.2 - 3.4 * u) + Vector3.new(0, -0.2, 0)
				fov = 64 - 16 * u; rollDeg = math.sin(el * 9) * 24; jitterMag = 0.16
			elseif el < 2.25 then
				local u = (el - 1.65) / 0.60
				camPos = t.Position + fwd * (5.8 + 5.4 * u) + Vector3.new(0, -0.2, 0)
				fov = 48 + 26 * u; rollDeg = math.sin(el * 18) * 10; jitterMag = 0.22
			else
				local u = math.clamp((el - 2.25) / 0.55, 0, 1)
				camPos = t.Position + fwd * (11.2 * (1 - u) + 5.6 * u) + Vector3.new(0, -0.4, 0)
				fov = 74 + 20 * u; rollDeg = (math.random() - 0.5) * 24; jitterMag = 0.30
			end

		elseif activeKillId == "StompCrush" then
			-- #3 EL MARTILLO: Slammed flat onto TRUE FLOOR looking UP at towering 14-stud monster -> Giant Clawed Foot STOMPS lens!
			local liePos = Vector3.new(r.Position.X + fwd.X * 10.5, trueFloorY, r.Position.Z + fwd.Z * 10.5)
			if el < 0.55 then
				local u = el / 0.55
				camPos = Vector3.new(liePos.X, trueFloorY + 5.0 * (1 - u), liePos.Z)
				lookAt = h.Position
				fov = 72 + 12 * u; rollDeg = 18 * u; jitterMag = 0.35
			elseif el < 1.85 then
				local u = (el - 0.55) / 1.30
				-- Pulls slightly closer under the raised foot while framing BOTH his cocked head & giant clawed foot!
				camPos = Vector3.new(r.Position.X + fwd.X * (10.5 - 3.0 * u), trueFloorY, r.Position.Z + fwd.Z * (10.5 - 3.0 * u))
				lookAt = h.Position:Lerp(rf.Position, math.min(0.65, u))
				fov = 84; rollDeg = 14 + math.sin(el * 6) * 4; jitterMag = 0.08
			else
				-- Tracks straight under the descending massive clawed foot -> SHATTERED LENS!
				local u = math.clamp((el - 1.85) / 0.50, 0, 1)
				camPos = Vector3.new(rf.Position.X + fwd.X * (3.8 * (1 - u) + 1.2 * u), trueFloorY, rf.Position.Z + fwd.Z * (3.8 * (1 - u) + 1.2 * u))
				lookAt = rf.Position
				fov = 84 + 18 * u; rollDeg = 14 + (math.random() - 0.5) * 20; jitterMag = 0.48
			end

		elseif activeKillId == "SlashDrag" then
			-- #4 EL DESGARRO: Instant 3-Claw Slash -> Falls SIDEWAYS (Roll 78°) on TRUE FLOOR -> Dragged into Shadows!
			local dragDist = 10.5
			local floorPos = Vector3.new(r.Position.X + fwd.X * dragDist, trueFloorY, r.Position.Z + fwd.Z * dragDist)
			if el < 0.45 then
				local u = el / 0.45
				camPos = Vector3.new(floorPos.X, trueFloorY + 4.0 * (1 - u), floorPos.Z)
				lookAt = h.Position
				fov = 76; rollDeg = 78 * u; jitterMag = 0.50
			else
				camPos = floorPos
				lookAt = t.Position:Lerp(h.Position, 0.55)
				fov = 80; rollDeg = 78 + math.sin(el * 16) * 6; jitterMag = 0.22
			end

		elseif activeKillId == "PuppetTwist" then
			-- #5 EL TEATRO DE TITERES: Suspended watching full-body happy clap -> Stalk up to 8.2 studs -> 148° NECK SNAP -> Upside down!
			if el < 1.40 then
				camPos = r.Position + fwd * 18.0 + Vector3.new(0, 2.5 + math.sin(el * 4) * 0.25, 0)
				lookAt = t.Position:Lerp(h.Position, 0.65)
				fov = 60; rollDeg = math.sin(el * 3) * 4; jitterMag = 0.04
			elseif el < 2.38 then
				local u = (el - 1.40) / 0.98
				camPos = h.Position + fwd * (17.5 * (1 - u) + 8.0 * u) + Vector3.new(0, -0.3, 0)
				lookAt = h.Position
				fov = 60 - 12 * u; rollDeg = 0; jitterMag = 0.04 + 0.14 * u
			elseif el < 2.55 then
				local u = math.clamp((el - 2.38) / 0.12, 0, 1)
				camPos = h.Position + fwd * 8.0 + Vector3.new(0, -0.3, 0)
				lookAt = h.Position
				fov = 48 + 26 * u; rollDeg = 148 * u; jitterMag = 0.55
			else
				local u = math.clamp((el - 2.55) / 0.45, 0, 1)
				camPos = Vector3.new(r.Position.X + fwd.X * 14.0, trueFloorY + 5.0 * (1 - u), r.Position.Z + fwd.Z * 14.0)
				lookAt = h.Position
				fov = 74; rollDeg = 148; jitterMag = 0.04
			end

		else
			-- #6 LA GARGANTA ABISAL (SpiderSwallow): Pinned on TRUE FLOOR looking UP as giant open mouth descends slowly!
			local pinPos = Vector3.new(r.Position.X + fwd.X * 9.5, trueFloorY, r.Position.Z + fwd.Z * 9.5)
			local u = math.clamp((el - 0.85) / 1.90, 0, 1)
			local endPos = h.Position + fwd * 5.8 + Vector3.new(0, -1.0, 0)
			camPos = pinPos:Lerp(endPos, u)
			lookAt = h.Position + Vector3.new(0, -0.8, 0)
			fov = 78 + 20 * u; rollDeg = math.sin(el * 12) * (5 + 10 * u); jitterMag = 0.08 + 0.22 * u

			if el >= 1.35 then
				local iris = math.clamp((el - 1.35) / 1.40, 0, 1)
				for idx, f in ipairs(irisBorders) do
					f.Visible = true
					if idx <= 2 then f.Size = UDim2.fromScale(1, 0.52 * iris)
					else f.Size = UDim2.fromScale(0.52 * iris, 1) end
				end
			end
		end

		local jitter = Vector3.new((math.random() - 0.5) * jitterMag, (math.random() - 0.5) * jitterMag, (math.random() - 0.5) * jitterMag)
		local finalPos = camPos + jitter
		camera.CFrame = CFrame.lookAt(finalPos, lookAt) * CFrame.Angles(0, 0, math.rad(rollDeg))
		camera.FieldOfView = fov

		-- Position dramatic horror under-light right beneath camera pointing at Barney!
		-- Balanced contrast so Barney's real purple fur texture and white teeth don't blow out.
		killSpot.Brightness = 6.5
		killLightPart.CFrame = CFrame.lookAt(finalPos + Vector3.new(0, -1.6, 0), lookAt)
		killSpot.Enabled = true
		return
	end

	-- Floor-drag camera (TentacleGrab [E] struggle)
	if isFloorDragged and floorDragHead and floorDragHead.Parent and char then
		local pRoot = char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if pRoot then
			setLocalCharHidden(true)
			camera.CameraType = Enum.CameraType.Scriptable
			local dragPos = Vector3.new(pRoot.Position.X, math.max(1.6, pRoot.Position.Y - 1.4), pRoot.Position.Z)
			local sj = Vector3.new((math.random() - 0.5) * 0.16, (math.random() - 0.5) * 0.10, (math.random() - 0.5) * 0.16)
			camera.CFrame = CFrame.lookAt(dragPos + sj, floorDragHead.Position) * CFrame.Angles(0, 0, math.rad(math.sin(os.clock() * 14) * 8))
			camera.FieldOfView = 80
			killLightPart.CFrame = CFrame.lookAt(dragPos + Vector3.new(0, -0.5, 0), floorDragHead.Position)
			killSpot.Enabled = true
			return
		end
	end

	killSpot.Enabled = false

	-- Normal gameplay: First-person bob + real edge proximity heartbeat + HUD
	if firstPerson and moving and hum then
		bobTime += dt * (if sprintingActive then 13.5 else 8.0)
		camera.CFrame = camera.CFrame * CFrame.new(math.cos(bobTime * 0.5) * (if sprintingActive then 0.08 else 0.03), math.sin(bobTime) * (if sprintingActive then 0.14 else 0.06), 0)
	end

	local dino = workspace:FindFirstChild("PurpleDinoMascot")
	local dinoState = if dino then ((dino:GetAttribute("DinoState") :: string?) or "Idle") else "None"
	local dinoDist = 999
	if dino and char then
		local dRoot = dino:FindFirstChild("HumanoidRootPart") :: BasePart?
		local pRoot = char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if dRoot and pRoot then dinoDist = (dRoot.Position - pRoot.Position).Magnitude end
	end

	if dinoDist < 50 then
		local fear = math.clamp(1 - dinoDist / 50, 0, 1)
		local beat = math.max(0, math.sin(os.clock() * (4.5 + fear * 11.5))) ^ 3
		setEdges(terrorEdges, 1 - (fear * 0.65 * (0.35 + 0.65 * beat)), Color3.fromRGB(105, 6, 18))
	else
		setEdges(terrorEdges, 1)
	end

	hud.Text = string.format(
		"  PURPLE DINO HORROR  |  State: %s (%.0f studs)\n  [SHIFT] Sprint   [V] %s   [1] Flashlight\n  6 UNIQUE KILLS:  [J] Devour   [H] Belly Hug\n  [B] Stomp Crush  [N] Slash&Drag  [K] Puppet\n  [M] Spider Swallow  |  [T] Snare  [F] Statue\n  [C] Claw   [R] Stun   [P] Freeze AI",
		dinoState, dinoDist, if firstPerson then "1st Person" else "3rd Person"
	)

	if shakeIntensity > 0.002 then
		camera.CFrame = camera.CFrame * CFrame.new((math.random() - 0.5) * shakeIntensity, (math.random() - 0.5) * shakeIntensity, 0)
		shakeIntensity = math.max(0, shakeIntensity - 3.6 * dt)
	end
end)

-- ============================================================================
-- SERVER FX EVENT DISPATCHER
-- ============================================================================
ClientHorrorFX.OnClientEvent:Connect(function(fx: string, payload: any)
	if fx == "HeavyFootstep" then
		shakeIntensity = math.max(shakeIntensity, tonumber(payload) or 0.25)

	elseif fx == "ClawHit" then
		shakeIntensity = 0.85
		setEdges(hitEdges, 0.15, Color3.fromRGB(165, 8, 16))
		tweenEdges(hitEdges, 0.65, 1)

	elseif fx == "TentacleFloorDragStart" then
		isFloorDragged = true
		floorDragHead = payload.head :: BasePart
		struggleFill.Size = UDim2.fromScale(0, 1)
		struggleBox.Visible = true
		setEdges(hitEdges, 0.25, Color3.fromRGB(72, 10, 88))

	elseif fx == "TentacleStruggleProgress" then
		TweenService:Create(struggleFill, TweenInfo.new(0.08), { Size = UDim2.fromScale(math.clamp(tonumber(payload) or 0, 0, 1), 1) }):Play()

	elseif fx == "TentacleEscaped" or fx == "TentacleReleased" then
		isFloorDragged = false; floorDragHead = nil; struggleBox.Visible = false
		setLocalCharHidden(false)
		if camera and not activeKillId then camera.CameraType = Enum.CameraType.Custom; camera.FieldOfView = 70 end
		tweenEdges(hitEdges, 0.35, 1)

	elseif fx == "StatueBreakScare" then
		shakeIntensity = 0.8

	elseif fx == "KillSequenceStart" then
		isFloorDragged = false; struggleBox.Visible = false
		hideAllKillOverlays()
		activeKillId = payload.killId
		killStart = os.clock()
		killImpacted = false
		killParts = { head = payload.head, torso = payload.torso, rightFoot = payload.rightFoot, root = payload.root }
		playKillSound(activeKillId)

		if activeKillId == "SlashDrag" then
			clawSlashUI.Visible = true
			if horrorBlur then horrorBlur.Size = 9; TweenService:Create(horrorBlur, TweenInfo.new(1.2), { Size = 2 }):Play() end
			setEdges(hitEdges, 0.15, Color3.fromRGB(175, 10, 18))
		elseif activeKillId == "BellyHug" then
			setEdges(hitEdges, 0.22, Color3.fromRGB(36, 48, 12))
		else
			setEdges(hitEdges, 0.35, Color3.fromRGB(115, 8, 20))
		end

	elseif fx == "KillCue" then
		local cue = payload.cue
		if cue == "HeadTiltFreeze" then
			setEdges(hitEdges, 0.48, Color3.fromRGB(34, 4, 24))
		elseif cue == "JawCrack1" then
			shakeIntensity = math.max(shakeIntensity, 0.45)
			setEdges(hitEdges, 0.38, Color3.fromRGB(82, 6, 28))
			tweenEdges(hitEdges, 0.22, 0.46)
		elseif cue == "JawDislocate" or cue == "MouthDescend" then
			lensDrops.Visible = true
			shakeIntensity = math.max(shakeIntensity, 0.7)
			setEdges(hitEdges, 0.30, Color3.fromRGB(98, 6, 26))
		elseif cue == "BellyRipOpen" then
			lensDrops.Visible = true
			setEdges(hitEdges, 0.18, Color3.fromRGB(125, 14, 68))
		elseif cue == "Tentacles" then
			tweenEdges(hitEdges, 0.5, 0.22)
		elseif cue == "DollyRush" then
			tweenEdges(hitEdges, 0.45, 0.10)
		end

	elseif fx == "KillImpact" then
		killImpacted = true
		clientJawOpen = 0
		updateProceduralMaw(nil, 0, os.clock())
		local kid = payload.killId
		local msg = "SIGNAL LOST\nPLAYTIME ENDED"
		local rec = "● REC   CAM-04   00:00:00"

		if kid == "ClassicDevour" then
			upperJawUI.Visible = true; lowerJawUI.Visible = true
			upperJawUI.Position = UDim2.new(0, 0, -0.62, 0); lowerJawUI.Position = UDim2.new(0, 0, 1.06, 0)
			TweenService:Create(upperJawUI, TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.new(0, 0, 0, 0) }):Play()
			TweenService:Create(lowerJawUI, TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.new(0, 0, 0.44, 0) }):Play()
		elseif kid == "BellyHug" then
			msg = "COME INSIDE...\nSTAY FOREVER"; rec = "● REC   SUIT-INTERNAL   ERR"
		elseif kid == "StompCrush" then
			shatterUI.Visible = true
			setEdges(hitEdges, 0.05, Color3.fromRGB(230, 40, 40))
			msg = "LENS DESTROYED\nSIGNAL DEAD"; rec = "✕ OPTICS FAILURE   CAM-04"
		elseif kid == "SlashDrag" then
			msg = "DRAGGED INTO\nTHE DARK"; rec = "● REC   CORRIDOR-B   NO SIGNAL"
		elseif kid == "PuppetTwist" then
			msg = "THANKS FOR\nPLAYING!"; rec = "● SHOWTIME   STAGE-01"
		elseif kid == "SpiderSwallow" then
			msg = "SWALLOWED\nWHOLE"; rec = "● REC   VENT-WEST   LOST"
		end

		vhsCenterText.Text = msg
		vhsRecLabel.Text = rec
		vhsCenterText.TextTransparency = 0
		vhsRecLabel.TextTransparency = 0

		local blackDelay = if kid == "PuppetTwist" then 0.65 elseif kid == "StompCrush" then 0.32 else 0.16
		task.delay(blackDelay, function()
			vhsFrame.Visible = true
			vhsFrame.BackgroundTransparency = 0
			vhsActive = true
		end)

		task.delay(2.55, function()
			killAudioPlayer:Stop()
			activeKillId = nil
			vhsActive = false
			setLocalCharHidden(false)
			hideAllKillOverlays()
			if camera then camera.CameraType = Enum.CameraType.Custom; camera.FieldOfView = 70 end
			applyCameraMode()
			-- Clean fade-out of BOTH background AND VHS red text!
			TweenService:Create(vhsFrame, TweenInfo.new(0.5), { BackgroundTransparency = 1 }):Play()
			TweenService:Create(vhsCenterText, TweenInfo.new(0.4), { TextTransparency = 1 }):Play()
			TweenService:Create(vhsRecLabel, TweenInfo.new(0.4), { TextTransparency = 1 }):Play()
			tweenEdges(hitEdges, 0.45, 1)
			task.delay(0.55, function() vhsFrame.Visible = false end)
		end)
	end
end)

-- Flashlight Stun Sensor & Gaze Tracker
local lastLooking = false
local accum = 0
RunService.Heartbeat:Connect(function(dt)
	accum += dt
	if accum < 0.1 then return end
	local step = accum; accum = 0
	local dino = workspace:FindFirstChild("PurpleDinoMascot")
	if not (dino and dino:IsA("Model") and camera) then return end
	local head = dino:FindFirstChild("Head") :: BasePart?
	if not head then return end

	local toHead = head.Position - camera.CFrame.Position
	local dist = toHead.Magnitude
	local dot = toHead.Unit:Dot(camera.CFrame.LookVector)
	local looking = dist < 72 and dot > 0.72
	if looking ~= lastLooking then lastLooking = looking; PlayerGazeState:FireServer(looking) end

	local char = player.Character
	local tool = char and char:FindFirstChildOfClass("Tool")
	local spot = tool and tool:FindFirstChildWhichIsA("SpotLight", true)
	if spot and spot.Enabled and dist <= spot.Range and dot > 0.88 then FlashlightExpose:FireServer(step) end
end)
