local tool = script.Parent
local lens = tool:WaitForChild("Lens")
local beam = lens:WaitForChild("FlashBeam")
tool.Activated:Connect(function()
	beam.Enabled = not beam.Enabled
	lens.Material = if beam.Enabled then Enum.Material.Neon else Enum.Material.SmoothPlastic
end)
