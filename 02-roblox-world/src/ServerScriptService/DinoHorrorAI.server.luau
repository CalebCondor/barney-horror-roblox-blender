--!strict
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage:WaitForChild("DinoHorrorConfig"))
local remotes = ReplicatedStorage:WaitForChild("DinoHorrorRemotes")
local ClientHorrorFX = remotes:WaitForChild("ClientHorrorFX") :: RemoteEvent
local FlashlightExpose = remotes:WaitForChild("FlashlightExpose") :: RemoteEvent
local PlayerGazeState = remotes:WaitForChild("PlayerGazeState") :: RemoteEvent
local DebugTriggerState = remotes:WaitForChild("DebugTriggerState") :: RemoteEvent
local PlayerSprintState = remotes:WaitForChild("PlayerSprintState") :: RemoteEvent
local TentacleStrugglePulse = remotes:WaitForChild("TentacleStrugglePulse") :: RemoteEvent

-- Track player stamina/sprint state for contextual Kill Director!
local playerSprinting: { [Player]: boolean } = {}
local playerLowStamina: { [Player]: boolean } = {}

PlayerSprintState.OnServerEvent:Connect(function(plr: Player, isSprinting: boolean, lowStam: boolean?)
	playerSprinting[plr] = isSprinting == true
	playerLowStamina[plr] = lowStam == true
	local char = plr.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum and hum.Health > 0 and hum.WalkSpeed > 0 then
		hum.WalkSpeed = if isSprinting then 26 else 14
	end
end)

Players.PlayerAdded:Connect(function(plr)
	plr.CharacterAdded:Connect(function(char)
		local hum = char:WaitForChild("Humanoid", 5) :: Humanoid?
		if hum then hum.WalkSpeed = 14 end
		task.delay(0.35, function()
			local bp = plr:FindFirstChildOfClass("Backpack")
			local flash = bp and bp:FindFirstChild("Flashlight")
			if flash and hum and char.Parent then hum:EquipTool(flash :: Tool) end
		end)
	end)
end)

local function waitForDino(): Model
	while true do
		local m = workspace:FindFirstChild("PurpleDinoMascot")
		if m and m:IsA("Model") and m:FindFirstChildOfClass("Humanoid") then return m end
		task.wait(0.25)
	end
end

local model = waitForDino()
local humanoid = model:WaitForChild("Humanoid") :: Humanoid
local rootPart = (model:FindFirstChild("HumanoidRootPart") or model.PrimaryPart) :: BasePart
local head = (model:FindFirstChild("Head") or rootPart) :: BasePart
local upperTorso = (model:FindFirstChild("UpperTorso") or rootPart) :: BasePart
local rightFoot = (model:FindFirstChild("RightFoot") or rootPart) :: BasePart

local defaultAnim = model:FindFirstChild("Animate")
if defaultAnim then defaultAnim:Destroy() end

local animator = humanoid:FindFirstChildOfClass("Animator")
if not animator then
	animator = Instance.new("Animator")
	animator.Parent = humanoid
end

local tracks: { [string]: AnimationTrack } = {}
for name, spec in pairs(Config.Animations) do
	if spec.Id and spec.Id ~= "" then
		local animObj = Instance.new("Animation")
		animObj.Name = name
		animObj.AnimationId = spec.Id
		local ok, tr = pcall(function() return animator:LoadAnimation(animObj) end)
		if ok and tr then
			tr.Looped = spec.Looped
			tr.Priority = spec.Priority
			tracks[name] = tr
		end
	end
end

local currentTrack: AnimationTrack? = nil
local function playTrack(name: string, fade: number?, speedOverride: number?)
	local tr = tracks[name]
	if not tr then return end
	local spec = Config.Animations[name]
	local spd = speedOverride or (if spec then spec.Speed else 1.0)
	if currentTrack == tr and tr.IsPlaying then
		tr:AdjustSpeed(spd)
		return
	end
	if currentTrack and currentTrack.IsPlaying then
		currentTrack:Stop(fade or 0.14)
	end
	tr:Play(fade or 0.14, 1.0, spd)
	currentTrack = tr
end

-- ============================================================================
-- MOUTH VFX + BELLY-RIP VFX (For Kill #2 "El Abrazo Triturador"!)
-- ============================================================================
local mouthAtt = head:FindFirstChild("MouthVFXAttachment") :: Attachment?
if not mouthAtt then
	mouthAtt = Instance.new("Attachment")
	mouthAtt.Name = "MouthVFXAttachment"
	mouthAtt.Position = Vector3.new(0, -1.1, -3.15)
	mouthAtt.Parent = head
end
for _, old in ipairs(mouthAtt:GetChildren()) do old:Destroy() end

local saliva = Instance.new("ParticleEmitter")
saliva.Color = ColorSequence.new(Color3.fromRGB(45, 8, 55), Color3.fromRGB(10, 2, 14))
saliva.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.30), NumberSequenceKeypoint.new(1, 0.08) })
saliva.Lifetime = NumberRange.new(0.6, 1.2)
saliva.Rate = 22
saliva.Speed = NumberRange.new(1.2, 3.5)
saliva.Acceleration = Vector3.new(0, -34, 0)
saliva.SpreadAngle = Vector2.new(32, 32)
saliva.Enabled = false
saliva.Parent = mouthAtt

local mist = Instance.new("ParticleEmitter")
mist.Color = ColorSequence.new(Color3.fromRGB(42, 6, 48), Color3.fromRGB(8, 3, 12))
mist.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.30), NumberSequenceKeypoint.new(0.5, 0.62), NumberSequenceKeypoint.new(1, 1.0) })
mist.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.3), NumberSequenceKeypoint.new(1, 4.6) })
mist.Lifetime = NumberRange.new(0.9, 1.8)
mist.Rate = 28
mist.Speed = NumberRange.new(1.8, 4.2)
mist.Drag = 2.6
mist.SpreadAngle = Vector2.new(45, 45)
mist.Enabled = false
mist.Parent = mouthAtt

local throatLight = Instance.new("PointLight")
throatLight.Color = Color3.fromRGB(165, 16, 52)
throatLight.Brightness = 0
throatLight.Range = 15
throatLight.Enabled = false
throatLight.Parent = mouthAtt

-- Belly-rip dark smoke & interior glow (activates ONLY during Kill #2 BellyHug!)
local bellyAtt = upperTorso:FindFirstChild("BellyRipAttachment") :: Attachment?
if not bellyAtt then
	bellyAtt = Instance.new("Attachment")
	bellyAtt.Name = "BellyRipAttachment"
	bellyAtt.Position = Vector3.new(0, -0.9, -3.55)
	bellyAtt.Parent = upperTorso
end
for _, old in ipairs(bellyAtt:GetChildren()) do old:Destroy() end

local bellyMist = Instance.new("ParticleEmitter")
bellyMist.Color = ColorSequence.new(Color3.fromRGB(36, 48, 12), Color3.fromRGB(22, 4, 30))
bellyMist.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 1.0) })
bellyMist.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.4), NumberSequenceKeypoint.new(1, 4.8) })
bellyMist.Lifetime = NumberRange.new(0.7, 1.4)
bellyMist.Rate = 36
bellyMist.Speed = NumberRange.new(2.5, 6.0)
bellyMist.SpreadAngle = Vector2.new(50, 50)
bellyMist.Enabled = false
bellyMist.Parent = bellyAtt

local bellyLight = Instance.new("PointLight")
bellyLight.Color = Color3.fromRGB(145, 18, 65)
bellyLight.Brightness = 0
bellyLight.Range = 14
bellyLight.Enabled = false
bellyLight.Parent = bellyAtt

-- ============================================================================
-- DROPPED FLASHLIGHT UNDER-LIGHTING PROP
-- ============================================================================
local function spawnDroppedFlashlight(targetChar: Model?, aimPart: BasePart?)
	if targetChar then
		local tBeam = targetChar:FindFirstChild("FlashBeam", true)
		if tBeam and tBeam:IsA("SpotLight") then
			tBeam.Enabled = false
			task.delay(3.8, function()
				if tBeam and tBeam.Parent then tBeam.Enabled = true end
			end)
		end
	end
	local aim = aimPart or head
	local dropPos = rootPart.Position + rootPart.CFrame.LookVector * 6.5 + rootPart.CFrame.RightVector * 1.4
	local floorY = math.max(0.35, rootPart.Position.Y - 6.6)
	local f = Instance.new("Part")
	f.Name = "DroppedFlashlightProp"
	f.Size = Vector3.new(0.5, 0.5, 2.0)
	f.Color = Color3.fromRGB(36, 38, 42)
	f.Material = Enum.Material.Metal
	f.Anchored = true
	f.CanCollide = false
	f.CFrame = CFrame.lookAt(Vector3.new(dropPos.X, floorY, dropPos.Z), aim.Position + Vector3.new(0, -0.3, 0))
	f.Parent = workspace
	local sl = Instance.new("SpotLight")
	sl.Face = Enum.NormalId.Front
	sl.Color = Color3.fromRGB(255, 246, 220)
	sl.Brightness = 14
	sl.Range = 36
	sl.Angle = 56
	sl.Shadows = true
	sl.Parent = f
	task.spawn(function()
		local endAt = os.clock() + 3.6
		while f.Parent and os.clock() < endAt do
			sl.Brightness = 11 + math.random() * 5
			task.wait(0.07)
		end
	end)
	Debris:AddItem(f, 3.8)
end

-- ============================================================================
-- 6 ORGANIC CUBIC-BEZIER TENTACLES (Supports Mouth OR Stitched-Belly Origin!)
-- ============================================================================
local oldTent = model:FindFirstChild("ThroatTentacles")
if oldTent then oldTent:Destroy() end
local tentacleFolder = Instance.new("Folder")
tentacleFolder.Name = "ThroatTentacles"
tentacleFolder.Parent = model

local NUM_TENTACLES = 6
local NUM_SEGS = 16
local tentacleSegs: { { { cyl: Part, bead: Part } } } = {}
local tentacleTipEmitters: { ParticleEmitter } = {}

for t = 1, NUM_TENTACLES do
	local chain = {}
	for s = 1, NUM_SEGS do
		local col = Color3.fromRGB(44, 10, 62)
		local cyl = Instance.new("Part")
		cyl.Shape = Enum.PartType.Cylinder
		cyl.Color = col
		cyl.Material = Enum.Material.SmoothPlastic
		cyl.Reflectance = 0.50
		cyl.Anchored = true
		cyl.CanCollide = false
		cyl.CanQuery = false
		cyl.Transparency = 1
		cyl.Parent = tentacleFolder

		local bead = Instance.new("Part")
		bead.Shape = Enum.PartType.Ball
		bead.Color = col
		bead.Material = Enum.Material.SmoothPlastic
		bead.Reflectance = 0.50
		bead.Anchored = true
		bead.CanCollide = false
		bead.CanQuery = false
		bead.Transparency = 1
		bead.Parent = tentacleFolder

		if s == NUM_SEGS then
			local spit = Instance.new("ParticleEmitter")
			spit.Color = ColorSequence.new(Color3.fromRGB(52, 8, 64), Color3.fromRGB(12, 2, 16))
			spit.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.22), NumberSequenceKeypoint.new(1, 0.04) })
			spit.Lifetime = NumberRange.new(0.25, 0.55)
			spit.Rate = 16
			spit.Speed = NumberRange.new(2, 6)
			spit.Acceleration = Vector3.new(0, -24, 0)
			spit.SpreadAngle = Vector2.new(45, 45)
			spit.Enabled = false
			spit.Parent = bead
			table.insert(tentacleTipEmitters, spit)
		end
		table.insert(chain, { cyl = cyl, bead = bead })
	end
	table.insert(tentacleSegs, chain)
end

local function evalBezier(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, t: number): Vector3
	local u = 1 - t
	return p0 * (u * u * u) + p1 * (3 * u * u * t) + p2 * (3 * u * t * t) + p3 * (t * t * t)
end

local tentacleExtend = 0
local tentacleMode = "None" -- "None" | "MouthCage" | "BellyRip" | "TargetSnare" | "PuppetBind" | "ChasePeek"
local tentacleTargetPos: Vector3? = nil
local jumpscareCamAnchor: Vector3? = nil

RunService.Heartbeat:Connect(function(dt)
	local desired = 0
	if tentacleMode == "MouthCage" or tentacleMode == "BellyRip" or tentacleMode == "TargetSnare" or tentacleMode == "PuppetBind" then
		desired = 1.0
	elseif tentacleMode == "ChasePeek" then
		desired = 0.16
	end
	local spd = if desired == 0 then 18 else 7.5
	tentacleExtend += (desired - tentacleExtend) * math.min(1, dt * spd)

	if tentacleExtend < 0.03 then
		for t = 1, NUM_TENTACLES do
			tentacleTipEmitters[t].Enabled = false
			for s = 1, NUM_SEGS do
				tentacleSegs[t][s].cyl.Transparency = 1
				tentacleSegs[t][s].bead.Transparency = 1
			end
		end
		return
	end

	local now = os.clock()
	local originPart = if tentacleMode == "BellyRip" then upperTorso else head
	local originOffset = if tentacleMode == "BellyRip"
		then CFrame.new(0, -0.9, -3.45)
		elseif tentacleMode == "MouthCage" then CFrame.new(0, -2.18, -1.55)
		else CFrame.new(0, -1.1, -3.05)
	local originPos = (originPart.CFrame * originOffset).Position
	local fwd = originPart.CFrame.LookVector
	local right = originPart.CFrame.RightVector
	local up = originPart.CFrame.UpVector

	local cageOffsets = {
		Vector2.new(-2.4,  1.8), Vector2.new( 2.4,  1.8),
		Vector2.new(-3.0,  0.0), Vector2.new( 3.0,  0.0),
		Vector2.new(-2.2, -1.7), Vector2.new( 2.2, -1.7),
	}

	for t = 1, NUM_TENTACLES do
		local tExt = if tentacleMode == "MouthCage"
			then math.clamp(tentacleExtend * 1.25 - (t - 1) * 0.05, 0, 1)
			else tentacleExtend
		tentacleTipEmitters[t].Enabled = (tExt > 0.4)
		local off = cageOffsets[t]
		local waveA = math.sin(now * 10.5 + t * 1.3) * 0.9
		local waveB = math.cos(now * 9.2 + t * 1.7) * 0.8

		local p0 = if tentacleMode == "MouthCage"
			then originPos + right * (off.X * 0.42) + up * (off.Y * 0.14)
			else originPos + right * (off.X * 0.18) + up * (off.Y * 0.15)
		local p1, p2, p3: Vector3

		if (tentacleMode == "MouthCage" or tentacleMode == "BellyRip") and jumpscareCamAnchor then
			local toCam = jumpscareCamAnchor - originPos
			local dist = math.max(1.5, toCam.Magnitude)
			local dir = toCam.Unit
			-- Wide organic S-curves bursting from left/right mouth corners like roblox_exact_tentacle_devour.png
			p1 = originPos + dir * (dist * 0.24) + right * (off.X * 0.72 + waveA * 0.50) + up * (off.Y * 0.40 + waveB * 0.42)
			p2 = originPos + dir * (dist * 0.66) + right * (off.X * 1.38 - waveA * 0.55) + up * (off.Y * 1.12 - waveB * 0.48)
			p3 = jumpscareCamAnchor + dir * 2.2 + right * (off.X * 0.96 + waveA * 0.28) + up * (off.Y * 0.84 + waveB * 0.28)
		elseif (tentacleMode == "TargetSnare" or tentacleMode == "PuppetBind") and tentacleTargetPos then
			local toTgt = tentacleTargetPos - originPos
			local dist = math.min(32, math.max(1.5, toTgt.Magnitude)) * tExt
			local dir = toTgt.Unit
			p1 = originPos + dir * (dist * 0.35) + right * (off.X * 0.9 + waveA) + up * (off.Y * 0.7 + waveB)
			p2 = originPos + dir * (dist * 0.72) + right * (off.X * 0.6 - waveA) + up * (off.Y * 0.5 - waveB)
			p3 = originPos + dir * dist + right * (off.X * 0.22) + up * (off.Y * 0.22)
		else
			local reach = 14 * tExt
			p1 = originPos + fwd * (reach * 0.35) + right * (off.X * 0.5 + waveA * 0.4) + up * (off.Y * 0.4 + waveB * 0.4)
			p2 = originPos + fwd * (reach * 0.72) + right * (off.X * 0.7 - waveA * 0.5) + up * (off.Y * 0.6 - waveB * 0.5)
			p3 = originPos + fwd * reach + right * (off.X * 0.4 + waveA * 0.6) + up * (off.Y * 0.4 + waveB * 0.6)
		end

		local prevPt = p0
		for s = 1, NUM_SEGS do
			local frac = s / NUM_SEGS
			local nextPt = evalBezier(p0, p1, p2, p3, frac * tExt)
			local segVec = nextPt - prevPt
			local rad = (0.48 * (1 - frac * 0.90) + 0.05) * math.min(1, tExt * 2.2)

			local item = tentacleSegs[t][s]
			item.cyl.Size = Vector3.new(math.max(0.1, segVec.Magnitude), rad, rad)
			if segVec.Magnitude > 0.01 then
				item.cyl.CFrame = CFrame.lookAt((prevPt + nextPt) * 0.5, nextPt) * CFrame.Angles(0, math.rad(90), 0)
			end
			item.cyl.Transparency = 0
			item.bead.Size = Vector3.new(rad * 1.06, rad * 1.06, rad * 1.06)
			item.bead.CFrame = CFrame.new(nextPt)
			item.bead.Transparency = 0
			prevPt = nextPt
		end
	end
end)

-- ============================================================================
-- ANTI-REPEAT KILL DIRECTOR (6 COMPLETELY UNIQUE DEATH ANIMATIONS!)
-- ============================================================================
local ALL_KILLS = { "ClassicDevour", "BellyHug", "StompCrush", "SlashDrag", "PuppetTwist", "SpiderSwallow" }
local lastKillId = ""

local state = "Idle"
local showcaseFrozen = false
local snaredPlayer: Player? = nil
local struggleCount = 0
local lastClaw = 0
local lastTentacle = 0
local lastStun = 0
local flashExposure = 0
local statueEnteredAt = 0
local statueWatched: { [Player]: boolean } = {}

local waypoints: { Vector3 } = {}
local wpFolder = workspace:FindFirstChild("DinoPatrolWaypoints")
if wpFolder then
	for _, p in ipairs(wpFolder:GetChildren()) do
		if p:IsA("BasePart") then table.insert(waypoints, p.Position) end
	end
end
local wpIdx = 1

local function setState(newState: string)
	if state == newState then return end
	state = newState
	model:SetAttribute("DinoState", newState)
	model:SetAttribute("StateEnteredAt", workspace:GetServerTimeNow())

	local openMouth = (newState == "Chase" or newState == "TentacleGrab" or newState == "KillSequence")
	saliva.Enabled = openMouth
	mist.Enabled = openMouth
	if not openMouth then
		throatLight.Enabled = false; throatLight.Brightness = 0
		bellyLight.Enabled = false; bellyLight.Brightness = 0
		bellyMist.Enabled = false
	end

	if newState == "Chase" then tentacleMode = "ChasePeek"
	elseif newState ~= "TentacleGrab" and newState ~= "KillSequence" then tentacleMode = "None" end

	if newState == "Idle" then playTrack("Idle", 0.25)
	elseif newState == "Patrol" then playTrack("PatrolWalk", 0.22)
	elseif newState == "Chase" then playTrack("ChaseSprint", 0.12)
	elseif newState == "Crawl" then playTrack("StalkCrawl", 0.18)
	elseif newState == "AttackClaw" then playTrack("ClawSwipe", 0.08)
	elseif newState == "TentacleGrab" then playTrack("TentacleReel", 0.10)
	elseif newState == "FriendlyStatue" then playTrack("FriendlyStatue", 0.15, 0.02)
	elseif newState == "StatueBreak" then playTrack("Idle", 0.05, 1.8)
	elseif newState == "StunRecoil" then playTrack("StunRecoil", 0.08)
	end
end

model:SetAttribute("DinoState", "Idle")
model:SetAttribute("StateEnteredAt", workspace:GetServerTimeNow())
model:SetAttribute("KillVariant", "ClassicDevour")
playTrack("Idle", 0.1)

local function facePos(pos: Vector3)
	local flat = Vector3.new(pos.X, rootPart.Position.Y, pos.Z)
	if (flat - rootPart.Position).Magnitude > 0.1 then
		rootPart.CFrame = CFrame.lookAt(rootPart.Position, flat)
	end
end

local function needsCrawl(): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { model }
	return workspace:Raycast(rootPart.Position, Vector3.new(0, Config.Movement.CrawlCeilingHeight, 0), params) ~= nil
end

local function chooseKillVariant(plr: Player, forced: string?): string
	if forced then
		lastKillId = forced
		return forced
	end
	if needsCrawl() and lastKillId ~= "SpiderSwallow" then
		lastKillId = "SpiderSwallow"; return "SpiderSwallow"
	end
	if playerLowStamina[plr] and lastKillId ~= "StompCrush" then
		lastKillId = "StompCrush"; return "StompCrush"
	end
	local hrp = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if hrp then
		local toPlr = (hrp.Position - rootPart.Position).Unit
		if hrp.CFrame.LookVector:Dot(toPlr) > 0.35 and lastKillId ~= "BellyHug" then
			lastKillId = "BellyHug"; return "BellyHug"
		end
	end
	if playerSprinting[plr] and lastKillId ~= "SlashDrag" then
		lastKillId = "SlashDrag"; return "SlashDrag"
	end
	-- Anti-repeat random pool across all 6 distinct kills!
	local pool = {}
	for _, k in ipairs(ALL_KILLS) do
		if k ~= lastKillId then table.insert(pool, k) end
	end
	local pick = pool[math.random(1, #pool)]
	lastKillId = pick
	return pick
end

-- ============================================================================
-- EXECUTE ANY OF THE 6 COMPLETELY DISTINCT KILL ANIMATIONS!
-- ============================================================================
local function executeKill(plr: Player, forcedVariant: string?)
	local killId = chooseKillVariant(plr, forcedVariant)
	model:SetAttribute("KillVariant", killId)
	setState("KillSequence")
	humanoid.WalkSpeed = 0
	humanoid:MoveTo(rootPart.Position)

	local char = plr.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local hrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if char then local ff = char:FindFirstChildOfClass("ForceField"); if ff then ff:Destroy() end end
	if hrp and hum then
		hum.WalkSpeed = 0
		hum.JumpPower = 0
		facePos(hrp.Position)
		hrp.Anchored = true
	end

	local payload = {
		killId = killId,
		head = head,
		torso = upperTorso,
		rightFoot = rightFoot,
		root = rootPart,
	}

	if killId == "ClassicDevour" then
		-- KILL #1: EL FESTIN (6-Act Lift -> 38° Micro-Freeze -> 2-Jerk Jaw Dislocation -> 6 Mouth Tentacles -> Dolly-Zoom -> Bite VHS)
		spawnDroppedFlashlight(char, head)
		saliva.Enabled = false
		mist.Enabled = false
		throatLight.Enabled = false
		throatLight.Brightness = 0
		tentacleMode = "None"
		model:SetAttribute("JawOpenAmount", 0)

		if hrp then
			local basePos = rootPart.Position + rootPart.CFrame.LookVector * 6.8
			local startY = math.max(2.5, rootPart.Position.Y - 3.6)
			local liftPos = Vector3.new(basePos.X, rootPart.Position.Y + 3.5, basePos.Z)
			local startPos = Vector3.new(basePos.X, startY, basePos.Z)
			hrp.CFrame = CFrame.lookAt(startPos, head.Position)
			jumpscareCamAnchor = head.Position + rootPart.CFrame.LookVector * 8.2 + Vector3.new(0, -0.8, 0)

			local liftStart = os.clock()
			local liftConn: RBXScriptConnection
			liftConn = RunService.Heartbeat:Connect(function()
				if state ~= "KillSequence" or not (hrp and hrp.Parent) then
					liftConn:Disconnect()
					return
				end
				local u = math.clamp((os.clock() - liftStart) / 0.45, 0, 1)
				local eased = 1 - (1 - u) * (1 - u)
				hrp.CFrame = CFrame.lookAt(startPos:Lerp(liftPos, eased), head.Position)
				if u >= 1 then
					liftConn:Disconnect()
				end
			end)
		end

		playTrack("KillGrabLift", 0.05, 1.05)
		ClientHorrorFX:FireClient(plr, "KillSequenceStart", payload)

		-- Act 2 (0.50s - 0.95s): Uncanny 0.45s micro-freeze with 38° head tilt (mouth STILL closed!)
		task.delay(0.50, function()
			if state ~= "KillSequence" then return end
			local liftTrack = tracks["KillGrabLift"]
			if liftTrack and liftTrack.IsPlaying then
				liftTrack:AdjustSpeed(0.05)
			end
			ClientHorrorFX:FireClient(plr, "KillCue", { killId = killId, cue = "HeadTiltFreeze" })
		end)

		-- Act 3a (0.95s - 1.32s): Jaw Dislocation Jerk #1 (cracks ~48% open, red-violet glow starts, NO tentacles yet!)
		task.delay(0.95, function()
			if state ~= "KillSequence" then return end
			model:SetAttribute("JawOpenAmount", 0.48)
			throatLight.Color = Color3.fromRGB(190, 18, 65)
			throatLight.Range = 18
			throatLight.Brightness = 3.2
			throatLight.Enabled = true
			mist.Enabled = true
			saliva.Enabled = true
			ClientHorrorFX:FireClient(plr, "KillCue", { killId = killId, cue = "JawCrack1" })
		end)

		-- Act 3b (1.32s - 1.78s): Jaw Dislocation Jerk #2 (FULL 100% GAPE, surges light, NO tentacles until 1.78s!)
		task.delay(1.32, function()
			if state ~= "KillSequence" then return end
			model:SetAttribute("JawOpenAmount", 1.0)
			throatLight.Range = 22
			throatLight.Brightness = 8.0
			throatLight.Enabled = true
			playTrack("KillRoarDevour", 0.08, 0.95)
			ClientHorrorFX:FireClient(plr, "KillCue", { killId = killId, cue = "JawDislocate" })
		end)

		-- Act 4 (1.78s - 2.65s): 6 Bézier tentacles erupt FROM INSIDE the gaping open mouth!
		task.delay(1.78, function()
			if state ~= "KillSequence" then return end
			jumpscareCamAnchor = head.Position + rootPart.CFrame.LookVector * 8.2 + Vector3.new(0, -0.8, 0)
			tentacleMode = "MouthCage"
			ClientHorrorFX:FireClient(plr, "KillCue", { killId = killId, cue = "Tentacles" })
		end)

		-- Act 5 (2.65s - 3.32s): Dolly-zoom rush straight into the gaping glowing maw!
		task.delay(2.65, function()
			if state ~= "KillSequence" then return end
			jumpscareCamAnchor = head.Position + rootPart.CFrame.LookVector * 5.2 + Vector3.new(0, -1.0, 0)
			ClientHorrorFX:FireClient(plr, "KillCue", { killId = killId, cue = "DollyRush" })
		end)

		-- Act 6 (3.32s): Bite slam + VHS static!
		task.delay(3.32, function()
			if state ~= "KillSequence" then return end
			tentacleMode = "None"
			model:SetAttribute("JawOpenAmount", 0)
			throatLight.Enabled = false
			saliva.Enabled = false
			mist.Enabled = false
			ClientHorrorFX:FireClient(plr, "KillImpact", { killId = killId })
			if hrp and hrp.Parent then hrp.Anchored = false end
			if hum and hum.Parent then hum.Health = 0 end
		end)

	elseif killId == "BellyHug" then
		-- KILL #2: EL ABRAZO TRITURADOR (Bear Hug against Green Belly -> Stitches Rip -> Belly Tentacles!)
		spawnDroppedFlashlight(char, upperTorso)
		if hrp then
			hrp.CFrame = CFrame.lookAt(upperTorso.Position + rootPart.CFrame.LookVector * 3.8, upperTorso.Position)
			jumpscareCamAnchor = upperTorso.Position + rootPart.CFrame.LookVector * 8.8
		end
		playTrack("KillBearHug", 0.06, 1.0)
		ClientHorrorFX:FireClient(plr, "KillSequenceStart", payload)
		task.delay(1.75, function()
			if state ~= "KillSequence" then return end
			-- STITCHED BELLY RIPS OPEN -> Tentacles erupt from STOMACH!
			bellyLight.Enabled = true; bellyLight.Brightness = 5.0
			bellyMist.Enabled = true
			tentacleMode = "BellyRip"
			ClientHorrorFX:FireClient(plr, "KillCue", { killId = killId, cue = "BellyRipOpen" })
		end)
		task.delay(2.80, function()
			if state ~= "KillSequence" then return end
			tentacleMode = "None"
			bellyLight.Enabled = false; bellyMist.Enabled = false
			ClientHorrorFX:FireClient(plr, "KillImpact", { killId = killId })
			if hrp and hrp.Parent then hrp.Anchored = false end
			if hum and hum.Parent then hum.Health = 0 end
		end)

	elseif killId == "StompCrush" then
		-- KILL #3: EL MARTILLO (Slammed Flat on Back -> Giant Clawed Foot Suspended -> STOMP SHATTERS LENS!)
		spawnDroppedFlashlight(char, head)
		if hrp then
			local floorY = math.max(1.2, rootPart.Position.Y - 5.5)
			local slamPos = rootPart.Position + rootPart.CFrame.LookVector * 5.2
			hrp.CFrame = CFrame.lookAt(Vector3.new(slamPos.X, floorY, slamPos.Z), head.Position)
		end
		playTrack("ClawSwipe", 0.05, 1.5)
		ClientHorrorFX:FireClient(plr, "KillSequenceStart", payload)
		task.delay(0.85, function()
			if state ~= "KillSequence" then return end
			playTrack("KillStompCrush", 0.08, 1.05)
			ClientHorrorFX:FireClient(plr, "KillCue", { killId = killId, cue = "FootRaise" })
		end)
		task.delay(2.35, function()
			if state ~= "KillSequence" then return end
			ClientHorrorFX:FireClient(plr, "KillImpact", { killId = killId })
			if hrp and hrp.Parent then hrp.Anchored = false end
			if hum and hum.Parent then hum.Health = 0 end
		end)

	elseif killId == "SlashDrag" then
		-- KILL #4: EL DESGARRO (Instant 3-Claw Slash -> Sideways Fall -> Physically Dragged Back into Shadows!)
		if hrp then
			hrp.CFrame = CFrame.lookAt(rootPart.Position + rootPart.CFrame.LookVector * 5.5, head.Position)
		end
		playTrack("ClawSwipe", 0.04, 1.75)
		ClientHorrorFX:FireClient(plr, "KillSequenceStart", payload)
		task.delay(0.55, function()
			if state ~= "KillSequence" then return end
			playTrack("KillGrabDragBack", 0.08, 1.25)
			ClientHorrorFX:FireClient(plr, "KillCue", { killId = killId, cue = "ShadowDrag" })
			-- Physically drag victim backward into the shadows!
			local dragDir = -rootPart.CFrame.LookVector
			local startT = os.clock()
			local conn: RBXScriptConnection
			conn = RunService.Heartbeat:Connect(function(dt)
				if state ~= "KillSequence" or (os.clock() - startT) > 2.0 or not (hrp and hrp.Parent) then
					conn:Disconnect(); return
				end
				rootPart.CFrame = rootPart.CFrame + dragDir * (8.5 * dt)
				local pPos = rootPart.Position + rootPart.CFrame.LookVector * 5.2
				hrp.CFrame = CFrame.lookAt(Vector3.new(pPos.X, math.max(1.2, rootPart.Position.Y - 5.2), pPos.Z), head.Position)
			end)
		end)
		task.delay(2.60, function()
			if state ~= "KillSequence" then return end
			ClientHorrorFX:FireClient(plr, "KillImpact", { killId = killId })
			if hrp and hrp.Parent then hrp.Anchored = false end
			if hum and hum.Parent then hum.Health = 0 end
		end)

	elseif killId == "PuppetTwist" then
		-- KILL #5: EL TEATRO DE TITERES (Suspended Puppet -> Happy Mascot Clap -> Stalk Close -> 145 deg NECK SNAP!)
		spawnDroppedFlashlight(char, head)
		if hrp then
			local suspPos = rootPart.Position + rootPart.CFrame.LookVector * 9.5 + Vector3.new(0, 3.2, 0)
			hrp.CFrame = CFrame.lookAt(suspPos, head.Position)
			tentacleTargetPos = suspPos
			tentacleMode = "PuppetBind"
		end
		playTrack("KillMascotClap", 0.06, 0.95)
		ClientHorrorFX:FireClient(plr, "KillSequenceStart", payload)
		task.delay(1.40, function()
			if state ~= "KillSequence" then return end
			playTrack("Idle", 0.12, 0.6)
			ClientHorrorFX:FireClient(plr, "KillCue", { killId = killId, cue = "StalkClose" })
		end)
		task.delay(2.45, function()
			if state ~= "KillSequence" then return end
			-- 145 DEG NECK SNAP -> Cheerfully waves goodbye as camera falls upside down!
			tentacleMode = "None"
			playTrack("FriendlyStatue", 0.08, 0.85)
			ClientHorrorFX:FireClient(plr, "KillImpact", { killId = killId })
			if hrp and hrp.Parent then hrp.Anchored = false end
			if hum and hum.Parent then hum.Health = 0 end
		end)

	else
		-- KILL #6: LA GARGANTA ABISAL (Spider Swallow -> Crawls Over You -> Giant Open Mouth Descends Slowly!)
		spawnDroppedFlashlight(char, head)
		if hrp then
			local floorY = math.max(1.2, rootPart.Position.Y - 5.5)
			local pinPos = rootPart.Position + rootPart.CFrame.LookVector * 5.2
			hrp.CFrame = CFrame.lookAt(Vector3.new(pinPos.X, floorY, pinPos.Z), head.Position)
			jumpscareCamAnchor = Vector3.new(pinPos.X, floorY + 0.5, pinPos.Z)
		end
		playTrack("KillLoomOver", 0.06, 0.85)
		ClientHorrorFX:FireClient(plr, "KillSequenceStart", payload)
		task.delay(0.95, function()
			if state ~= "KillSequence" then return end
			throatLight.Enabled = true; throatLight.Brightness = 5.5
			tentacleMode = "MouthCage"
			ClientHorrorFX:FireClient(plr, "KillCue", { killId = killId, cue = "MouthDescend" })
		end)
		task.delay(2.75, function()
			if state ~= "KillSequence" then return end
			tentacleMode = "None"
			throatLight.Enabled = false
			ClientHorrorFX:FireClient(plr, "KillImpact", { killId = killId })
			if hrp and hrp.Parent then hrp.Anchored = false end
			if hum and hum.Parent then hum.Health = 0 end
		end)
	end

	task.delay(4.35, function()
		jumpscareCamAnchor = nil
		tentacleTargetPos = nil
		tentacleMode = "None"
		model:SetAttribute("JawOpenAmount", 0)
		if state == "KillSequence" then setState("Patrol") end
	end)
end

-- ============================================================================
-- CLAW SWIPE, FLOOR-DRAG TENTACLE SNARE (+[E] ESCAPE), STUN & FRIENDLY STATUE
-- ============================================================================
local function performClawSwipe(plr: Player)
	setState("AttackClaw")
	lastClaw = os.clock()
	humanoid.WalkSpeed = 6
	local hrp = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if hrp then facePos(hrp.Position) end
	task.delay(0.42, function()
		if state ~= "AttackClaw" then return end
		local c = plr.Character
		local h = c and c:FindFirstChildOfClass("Humanoid")
		local tHrp = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
		if h and h.Health > 0 and tHrp and (tHrp.Position - rootPart.Position).Magnitude <= Config.Combat.ClawRange + 3.5 then
			h:TakeDamage(Config.Combat.ClawDamage)
			ClientHorrorFX:FireClient(plr, "ClawHit")
		end
	end)
	task.delay(1.15, function()
		if state == "AttackClaw" then setState("Chase") end
	end)
end

local function triggerStunRecoil()
	if snaredPlayer then
		local h = snaredPlayer.Character and snaredPlayer.Character:FindFirstChildOfClass("Humanoid")
		if h then h.WalkSpeed = 14 end
		ClientHorrorFX:FireClient(snaredPlayer, "TentacleReleased")
		snaredPlayer = nil
	end
	tentacleTargetPos = nil
	tentacleMode = "None"
	setState("StunRecoil")
	humanoid.WalkSpeed = 0
	humanoid:MoveTo(rootPart.Position)
	task.delay(2.2, function()
		if state == "StunRecoil" then setState("Chase") end
	end)
end

local function performTentacleGrab(plr: Player)
	setState("TentacleGrab")
	lastTentacle = os.clock()
	humanoid.WalkSpeed = 0
	humanoid:MoveTo(rootPart.Position)
	throatLight.Enabled = true
	throatLight.Brightness = 3.4
	tentacleMode = "TargetSnare"

	local c = plr.Character
	local h = c and c:FindFirstChildOfClass("Humanoid")
	local hrp = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
	if hrp then
		facePos(hrp.Position)
		tentacleTargetPos = hrp.Position
	end

	task.delay(0.38, function()
		if state ~= "TentacleGrab" or not (h and h.Health > 0 and hrp) then return end
		if (hrp.Position - rootPart.Position).Magnitude <= Config.Combat.TentacleMaxRange + 6 then
			snaredPlayer = plr
			struggleCount = 0
			h.WalkSpeed = 0
			ClientHorrorFX:FireClient(plr, "TentacleFloorDragStart", { head = head, goal = Config.Combat.TentacleStruggleGoal })

			local t0 = os.clock()
			local conn: RBXScriptConnection
			conn = RunService.Heartbeat:Connect(function(dt)
				if state ~= "TentacleGrab" or snaredPlayer ~= plr or h.Health <= 0 then
					conn:Disconnect(); tentacleTargetPos = nil
					if h.Parent then h.WalkSpeed = 14 end
					return
				end
				if struggleCount >= Config.Combat.TentacleStruggleGoal then
					conn:Disconnect(); snaredPlayer = nil; tentacleTargetPos = nil
					if h.Parent then h.WalkSpeed = 14 end
					ClientHorrorFX:FireClient(plr, "TentacleEscaped")
					triggerStunRecoil()
					return
				end
				tentacleTargetPos = hrp.Position + Vector3.new(0, -1.2, 0)
				local goal = rootPart.Position + rootPart.CFrame.LookVector * 7.2
				local delta = Vector3.new(goal.X - hrp.Position.X, 0, goal.Z - hrp.Position.Z)
				if delta.Magnitude <= 2.0 or (os.clock() - t0) >= 2.2 then
					conn:Disconnect(); tentacleTargetPos = nil; snaredPlayer = nil
					ClientHorrorFX:FireClient(plr, "TentacleReleased")
					executeKill(plr, "SpiderSwallow") -- Failed [E] drag chains into Kill #6 SpiderSwallow!
					return
				end
				hrp.CFrame = CFrame.lookAt(hrp.Position + delta.Unit * math.min(delta.Magnitude, Config.Combat.TentacleReelSpeed * dt), head.Position)
			end)
		end
	end)
	task.delay(3.0, function()
		if state == "TentacleGrab" then
			tentacleTargetPos = nil; snaredPlayer = nil; tentacleMode = "None"
			ClientHorrorFX:FireClient(plr, "TentacleReleased")
			setState("Chase")
		end
	end)
end

TentacleStrugglePulse.OnServerEvent:Connect(function(plr: Player)
	if state == "TentacleGrab" and snaredPlayer == plr then
		struggleCount += 1
		ClientHorrorFX:FireClient(plr, "TentacleStruggleProgress", struggleCount / Config.Combat.TentacleStruggleGoal)
	end
end)

local function enterFriendlyStatue()
	setState("FriendlyStatue")
	statueEnteredAt = os.clock()
	table.clear(statueWatched)
	humanoid.WalkSpeed = 0
	humanoid:MoveTo(rootPart.Position)
end

local function breakFriendlyStatue(plr: Player?, instantAmbush: boolean?)
	if state ~= "FriendlyStatue" then return end
	if instantAmbush and plr then
		executeKill(plr, "PuppetTwist") -- Friendly Statue ambush chains into Kill #5 PuppetTwist!
		return
	end
	setState("StatueBreak")
	if plr then ClientHorrorFX:FireClient(plr, "StatueBreakScare", head) end
	task.delay(0.75, function()
		if state == "StatueBreak" then setState("Chase") end
	end)
end

FlashlightExpose.OnServerEvent:Connect(function(_plr, dt: number)
	if typeof(dt) ~= "number" or dt <= 0 or dt > 0.4 then return end
	if os.clock() - lastStun < Config.Combat.FlashlightStunCooldown then return end
	if state == "StunRecoil" or state == "KillSequence" then return end
	flashExposure += dt
	if flashExposure >= Config.Combat.FlashlightStunThreshold then
		flashExposure = 0; lastStun = os.clock()
		triggerStunRecoil()
	end
end)

PlayerGazeState.OnServerEvent:Connect(function(plr, isLooking: boolean)
	local was = statueWatched[plr] == true
	statueWatched[plr] = isLooking
	if state == "FriendlyStatue" and was and not isLooking then breakFriendlyStatue(plr, false) end
end)

-- Debug Hotkeys for ALL 6 Unique Kills + Abilities!
DebugTriggerState.OnServerEvent:Connect(function(plr, action: string)
	if action == "ToggleFreeze" then
		showcaseFrozen = not showcaseFrozen; humanoid.WalkSpeed = 0; setState("Idle")
	elseif action == "FriendlyStatue" then showcaseFrozen = true; enterFriendlyStatue()
	elseif action == "TentacleGrab" then performTentacleGrab(plr)
	elseif action == "ClawSwipe" then performClawSwipe(plr)
	elseif action == "StunRecoil" then triggerStunRecoil()
	elseif action == "Kill1_ClassicDevour" then executeKill(plr, "ClassicDevour")
	elseif action == "Kill2_BellyHug" then executeKill(plr, "BellyHug")
	elseif action == "Kill3_StompCrush" then executeKill(plr, "StompCrush")
	elseif action == "Kill4_SlashDrag" then executeKill(plr, "SlashDrag")
	elseif action == "Kill5_PuppetTwist" then executeKill(plr, "PuppetTwist")
	elseif action == "Kill6_SpiderSwallow" then executeKill(plr, "SpiderSwallow")
	end
end)

-- Heavy footstep shockwaves
task.spawn(function()
	while model.Parent do
		if state == "Chase" or state == "Patrol" or state == "Crawl" then
			local interval = if state == "Chase" then 0.34 elseif state == "Crawl" then 0.48 else 0.72
			for _, plr in ipairs(Players:GetPlayers()) do
				local hrp = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
				if hrp then
					local d = (hrp.Position - rootPart.Position).Magnitude
					if d < 62 then
						ClientHorrorFX:FireClient(plr, "HeavyFootstep", math.clamp(1 - d / 62, 0.06, 1) * (if state == "Chase" then 0.48 else 0.18))
					end
				end
			end
			task.wait(interval)
		else
			task.wait(0.25)
		end
	end
end)

RunService.Heartbeat:Connect(function(dt)
	if flashExposure > 0 then flashExposure = math.max(0, flashExposure - Config.Combat.FlashlightStunDecay * dt) end
end)

local function findNearestPlayer(): (Player?, number)
	local best: Player? = nil; local bestD = math.huge
	for _, plr in ipairs(Players:GetPlayers()) do
		local c = plr.Character
		local h = c and c:FindFirstChildOfClass("Humanoid")
		local hrp = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
		if h and h.Health > 0 and hrp then
			local d = (hrp.Position - rootPart.Position).Magnitude
			if d < bestD and d <= Config.Movement.VisionRange then best = plr; bestD = d end
		end
	end
	return best, bestD
end

-- Main AI Loop (2.5s opening spotlight stare!)
task.spawn(function()
	task.wait(2.5)
	while model.Parent do
		local busy = (state == "AttackClaw" or state == "TentacleGrab" or state == "KillSequence" or state == "StunRecoil" or state == "StatueBreak")
		if not busy and not showcaseFrozen then
			local plr, dist = findNearestPlayer()
			if state == "FriendlyStatue" then
				if plr and dist <= Config.Combat.StatueAmbushKillDist then
					breakFriendlyStatue(plr, true)
				elseif plr and dist <= Config.Combat.StatueTriggerDistance then
					breakFriendlyStatue(plr, false)
				elseif os.clock() - statueEnteredAt >= Config.Combat.StatueHoldMaxSeconds then
					setState("Patrol")
				end
			elseif plr then
				local c = plr.Character
				local h = c and c:FindFirstChildOfClass("Humanoid")
				local hrp = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
				local now = os.clock()
				if h and hrp then
					if dist <= Config.Combat.JumpscareTriggerDist and h.Health <= Config.Combat.JumpscareLowHPThreshold then
						executeKill(plr, nil) -- Anti-Repeat Contextual Kill Director chooses from ALL 6 kills!
					elseif dist <= Config.Combat.ClawRange and (now - lastClaw) >= Config.Combat.ClawCooldown then
						performClawSwipe(plr)
					elseif dist >= Config.Combat.TentacleMinRange and dist <= Config.Combat.TentacleMaxRange and (now - lastTentacle) >= Config.Combat.TentacleCooldown and not needsCrawl() then
						performTentacleGrab(plr)
					else
						if needsCrawl() then setState("Crawl"); humanoid.WalkSpeed = Config.Movement.CrawlSpeed
						else setState("Chase"); humanoid.WalkSpeed = Config.Movement.ChaseSpeed end
						humanoid:MoveTo(hrp.Position)
					end
				end
			else
				if #waypoints > 0 then
					local wp = waypoints[wpIdx]
					if (rootPart.Position - wp).Magnitude < 6 then
						wpIdx = (wpIdx % #waypoints) + 1
						if math.random() < Config.Combat.StatueChanceOnPatrol then enterFriendlyStatue()
						else setState("Idle"); humanoid.WalkSpeed = 0; task.wait(2.4) end
					else
						setState("Patrol"); humanoid.WalkSpeed = Config.Movement.PatrolSpeed; humanoid:MoveTo(wp)
					end
				else
					setState("Idle")
				end
			end
		end
		task.wait(0.14)
	end
end)

-- Attribute listener for instant server-side kill verification without touching Client CameraType
model:GetAttributeChangedSignal("TestKillTrigger"):Connect(function()
	local kid = model:GetAttribute("TestKillTrigger")
	if typeof(kid) == "string" and kid ~= "" then
		model:SetAttribute("TestKillTrigger", "")
		local plr = Players:GetPlayers()[1]
		if plr then
			showcaseFrozen = true
			executeKill(plr, kid)
		end
	end
end)
