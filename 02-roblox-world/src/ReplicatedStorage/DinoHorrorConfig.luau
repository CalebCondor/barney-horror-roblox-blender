--!strict
local DinoHorrorConfig = {}

DinoHorrorConfig.Animations = {
	-- Locomotion & Base Combat
	Idle            = { Id = "rbxassetid://72538583929317",  Looped = true,  Speed = 0.85, Priority = Enum.AnimationPriority.Idle },
	PatrolWalk      = { Id = "rbxassetid://116124766104821", Looped = true,  Speed = 0.90, Priority = Enum.AnimationPriority.Movement },
	ChaseSprint     = { Id = "rbxassetid://70617968862346",  Looped = true,  Speed = 1.25, Priority = Enum.AnimationPriority.Movement },
	StalkCrawl      = { Id = "rbxassetid://122986347638792", Looped = true,  Speed = 1.10, Priority = Enum.AnimationPriority.Movement },
	ClawSwipe       = { Id = "rbxassetid://128742622095834", Looped = false, Speed = 1.35, Priority = Enum.AnimationPriority.Action2 },
	TentacleReel    = { Id = "rbxassetid://137153564428050", Looped = true,  Speed = 1.05, Priority = Enum.AnimationPriority.Action3 },
	FriendlyStatue  = { Id = "rbxassetid://121801131478958", Looped = true,  Speed = 1.00, Priority = Enum.AnimationPriority.Action },
	StunRecoil      = { Id = "rbxassetid://107043578285503", Looped = false, Speed = 1.00, Priority = Enum.AnimationPriority.Action4 },
	-- 6 Unique Kill Animations!
	KillGrabLift    = { Id = "rbxassetid://106826578026266", Looped = false, Speed = 1.15, Priority = Enum.AnimationPriority.Action4 }, -- #1 ClassicDevour
	KillRoarDevour  = { Id = "rbxassetid://134946218014471", Looped = false, Speed = 1.30, Priority = Enum.AnimationPriority.Action4 }, -- #1 ClassicDevour
	KillBearHug     = { Id = "rbxassetid://133293025672369", Looped = false, Speed = 1.05, Priority = Enum.AnimationPriority.Action4 }, -- #2 BellyHug
	KillStompCrush  = { Id = "rbxassetid://115544630015012", Looped = false, Speed = 1.15, Priority = Enum.AnimationPriority.Action4 }, -- #3 StompCrush
	KillGrabDragBack= { Id = "rbxassetid://132021319117346", Looped = true,  Speed = 1.20, Priority = Enum.AnimationPriority.Action4 }, -- #4 SlashDrag
	KillMascotClap  = { Id = "rbxassetid://83871204374292",  Looped = false, Speed = 1.00, Priority = Enum.AnimationPriority.Action4 }, -- #5 PuppetTwist
	KillLoomOver    = { Id = "rbxassetid://118379773805675", Looped = false, Speed = 0.85, Priority = Enum.AnimationPriority.Action4 }, -- #6 SpiderSwallow
}

DinoHorrorConfig.KillSounds = {
	ClassicDevour = { Id = "rbxassetid://81652896849775",  Volume = 1.25 }, -- #1 El Festín (toma_03_tetrico.wav)
	BellyHug      = { Id = "rbxassetid://114698650363704", Volume = 1.25 }, -- #2 El Abrazo Triturador (muerte_02_abrazo_tetrico_v2.wav)
	StompCrush    = { Id = "rbxassetid://132775805780930", Volume = 1.25 }, -- #3 El Martillo (toma_01_tetrico.wav)
	SlashDrag     = { Id = "rbxassetid://82492478690282",  Volume = 1.25 }, -- #4 El Desgarro (toma_01_tetrico.wav)
	PuppetTwist   = { Id = "rbxassetid://139229335875370", Volume = 1.25 }, -- #5 El Teatro de Títeres (muerte_05_teatro_tetrico_v2.wav)
	SpiderSwallow = { Id = "rbxassetid://80566174095161",  Volume = 1.25 }, -- #6 La Garganta Abisal (muerte_06_garganta_tetrico_v2.wav)
}

DinoHorrorConfig.Movement = {
	PatrolSpeed        = 11,
	CrawlSpeed         = 14,
	ChaseSpeed         = 22.5,
	VisionRange        = 85,
	HearingRange       = 42,
	CrawlCeilingHeight = 14.5,
}

DinoHorrorConfig.Combat = {
	ClawRange               = 10.5,
	ClawDamage              = 38,
	ClawCooldown            = 2.1,
	TentacleMinRange        = 13,
	TentacleMaxRange        = 30,
	TentacleCooldown        = 9.0,
	TentacleReelSpeed       = 15,
	TentacleStruggleGoal    = 7,
	JumpscareTriggerDist    = 7.5,
	JumpscareLowHPThreshold = 48,
	StatueChanceOnPatrol    = 0.28,
	StatueTriggerDistance   = 22,
	StatueAmbushKillDist    = 11,
	StatueHoldMaxSeconds    = 11.0,
	FlashlightStunThreshold = 0.95,
	FlashlightStunDecay     = 0.45,
	FlashlightStunCooldown  = 5.0,
}

return DinoHorrorConfig
