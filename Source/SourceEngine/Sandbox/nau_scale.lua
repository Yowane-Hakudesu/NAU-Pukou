-- Match the authored campus scale only. Sandbox owns input, loadout, HUD,
-- movement, weapon rendering and the camera, including vehicle / noclip views.
if game.GetMap() ~= "gm_nau_pukou" then return end
if SERVER then AddCSLuaFile() end

local unit = 16
local standing = Vector(0, 0, 1.655 * unit)
local crouched = Vector(0, 0, (1.655 - .495) * unit)
local scale = standing.z / 64
local radius = 16 * scale
local mins = Vector(-radius, -radius, 0)
local maxs = Vector(radius, radius, 72 * scale)
local duckMaxs = Vector(radius, radius, crouched.z + 3)
local function fit(p)
    p:SetHull(mins, maxs)
    p:SetHullDuck(mins, duckMaxs)
    p:SetViewOffset(standing)
    p:SetViewOffsetDucked(crouched)
    p:SetStepSize(18 * scale)
end

if SERVER then
    hook.Add("PlayerSpawn", "NAU.Scale.Spawn", function(p)
        if engine.ActiveGamemode() ~= "sandbox" then return end
        timer.Simple(0, function()
            if not IsValid(p) or not p:Alive() then return end
            p:SetModelScale(scale, 0)
            fit(p)
            p:SetCurrentViewOffset(p:Crouching() and crouched or standing)
        end)
    end)
else
    -- Player hulls need to match in client prediction after each respawn.
    hook.Add("SetupMove", "NAU.Scale.Predict", function(p)
        if p ~= LocalPlayer() or not p:Alive() then return end
        if math.abs(p:GetModelScale() - scale) > .001 then return end
        local _, hull = p:GetHull()
        if math.abs(hull.z - maxs.z) > .01 then fit(p) end
    end)
end
