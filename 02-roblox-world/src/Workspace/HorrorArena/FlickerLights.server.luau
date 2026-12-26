local arena = script.Parent.Parent
local lamps = {}
for _, d in ipairs(arena:GetChildren()) do
	if d.Name == "HallLamp" and d:IsA("BasePart") then
		table.insert(lamps, { part = d, light = d:FindFirstChildOfClass("SpotLight") })
	end
end
task.spawn(function()
	while true do
		task.wait(math.random(18, 50) * 0.1)
		local pick = lamps[math.random(1, #lamps)]
		if pick and pick.light then
			for _ = 1, math.random(2, 5) do
				pick.light.Enabled = false
				pick.part.Material = Enum.Material.SmoothPlastic
				task.wait(math.random(4, 12) * 0.01)
				pick.light.Enabled = true
				pick.part.Material = Enum.Material.Neon
				task.wait(math.random(4, 15) * 0.01)
			end
		end
	end
end)
