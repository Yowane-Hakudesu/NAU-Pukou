-- NAU Pukou | local single-player walk. No persistent bindings or global game settings.
if game.GetMap() ~= "gm_nau_pukou" or not game.SinglePlayer() then return end
local channel = "NAU.Pukou.Navigation"
if SERVER then
    AddCSLuaFile()
    AddCSLuaFile("nau_pukou/places.lua")
    AddCSLuaFile("nau_pukou/guide.lua")
    AddCSLuaFile("nau_pukou/flight.lua")
    AddCSLuaFile("nau_pukou/album.lua")
    util.AddNetworkString(channel)
end
local places = include("nau_pukou/places.lua")
local byid = {}
for _, p in ipairs(places) do byid[p.id] = p end
local stand = Vector(5.15,5.15,28.8)
local duck = Vector(5.15,5.15,18.3)
local lo = Vector(-5.15,-5.15,0)
local function shape(ply)
    if not IsValid(ply) or not ply:IsPlayer() then return end
    ply:SetHull(lo, stand)
    ply:SetHullDuck(lo, duck)
    ply:SetViewOffset(Vector(0,0,26.24))
    ply:SetViewOffsetDucked(Vector(0,0,15.36))
    ply:SetStepSize(7.36)
    ply:SetWalkSpeed(32)
    ply:SetRunSpeed(79)
    ply:SetSlowWalkSpeed(18)
    ply:SetCrouchedWalkSpeed(.54)
    ply:SetJumpPower(47)
end
if SERVER then
    local mask=include("nau_pukou/mask.lua")
    local function within(layer,pt)
        local col=math.floor(pt.x/16+1136.5)
        local row=math.floor(896.5-pt.y/16)+1
        local intervals=layer[row]
        if not intervals then return false end
        for i=1,#intervals,6 do
            local a=tonumber(intervals:sub(i,i+2),16)
            if col<a then return false end
            local b=tonumber(intervals:sub(i+3,i+5),16)
            if col<b then return true end
        end
        return false
    end
    local function trace(pt,ply,known)
        local floor=util.TraceHull({
            start=Vector(pt.x,pt.y,known and (pt.z+22) or 1400),
            endpos=Vector(pt.x,pt.y,known and (pt.z-62) or -240),
            mins=lo,maxs=stand,filter=ply,mask=MASK_PLAYERSOLID
        })
        if floor.StartSolid or not floor.Hit or floor.HitSky or floor.HitNormal.z<.68 then return end
        local target=floor.HitPos+Vector(0,0,1.2)
        if not util.IsInWorld(target) or target.z>660 or target.z< -215 then return end
        if known and math.abs(target.z-pt.z)>24 then return end
        if not known and not within(mask.ground,target) then return end
        return target
    end
    local function choose(pt,ply,known)
        if not isvector(pt) or pt.x~=pt.x or pt.y~=pt.y or math.abs(pt.x)>14155 or math.abs(pt.y)>14155 then return end
        local best=trace(pt,ply,known)
        if best then return best end
        for _,r in ipairs({9,19,32,52,85,123}) do
            for k=0,15 do
                local d=k*math.pi/8
                local at=pt+Vector(r*math.cos(d),r*math.sin(d),0)
                if math.abs(at.x)<14170 and math.abs(at.y)<14170 and within(mask.ground,at) then
                    local result=trace(at,ply,known)
                    if result then return result end
                end
            end
        end
    end
    local function gotoPoint(ply,target,yaw,pitch)
        if not isvector(target) then return false end
        if ply:InVehicle() then return false end
        ply:SetMoveType(MOVETYPE_WALK)
        ply:SetPos(target)
        ply:SetLocalVelocity(vector_origin)
        if yaw then ply:SetEyeAngles(Angle(pitch or 0,yaw,0)) end
        ply.NAUlast=target
        return true
    end
    hook.Add("PlayerSpawn","NAU.Pukou.Spawn",function(ply)
        timer.Simple(0,function()
            if not IsValid(ply) then return end
            ply:SetModelScale(.405,0)
            shape(ply)
            ply:SetGravity(.40)
            ply:SetCurrentViewOffset(Vector(0,0,26.24))
            local p=byid[3]
            gotoPoint(ply,choose(p.p,ply,true),p.yaw,p.pitch)
        end)
    end)
    hook.Add("PlayerNoClip","NAU.Pukou.Unstick",function(ply,entering)
        if entering then ply.NAUlast=nil end
    end)
    -- Decorative water is not a swimming volume. Move back to the last dry
    -- footing on entering deep water, without changing the sandbox globally.
    hook.Add("FinishMove","NAU.Pukou.Bank",function(ply,mv)
        if not ply:Alive() or ply:InVehicle() or ply:GetMoveType()~=MOVETYPE_WALK then return end
        local now=CurTime()
        if (ply.NAUcheck or 0)>now then return end
        ply.NAUcheck=now+.12
        local p=mv:GetOrigin()
        if p.z< -230 or (within(mask.water,p) and ply:OnGround()) then
            local dry=ply.NAUlast or choose(byid[3].p,ply,true)
            if dry then mv:SetOrigin(dry+Vector(0,0,.5)) mv:SetVelocity(vector_origin) end
        elseif ply:OnGround() and within(mask.ground,p) then
            ply.NAUlast=Vector(p.x,p.y,p.z)
        end
    end)
    net.Receive(channel,function(len,ply)
        if not IsValid(ply) or not ply:Alive() or ply:InVehicle() then return end
        if (ply.NAUrequest or 0)>CurTime() then return end
        ply.NAUrequest=CurTime()+.18
        local id=net.ReadUInt(10)
        local target
        if id==0 then
            local x,y=net.ReadInt(16),net.ReadInt(16)
            target=choose(Vector(x,y,0),ply,false)
        elseif byid[id] then
            target=choose(byid[id].p,ply,true)
        else return end
        local success=gotoPoint(ply,target,byid[id] and byid[id].yaw,byid[id] and byid[id].pitch)
        net.Start(channel)
        net.WriteBool(success)
        net.WriteUInt(id,10)
        net.Send(ply)
    end)
    concommand.Add("nau_test_landings",function(ply)
        if IsValid(ply) and not ply:IsListenServerHost() then return end
        if not IsValid(ply) then ply=player.GetAll()[1] end
        if not IsValid(ply) then return end
        local ok=0
        for _,p in ipairs(places) do
            local target=choose(p.p,ply,true)
            if target then ok=ok+1 end
            hook.Run("NAUPukouLandingTest",p.id,target,p.p)
            print("NAU_LAND",p.id,target and string.format("%.2f %.2f %.2f %.3f",target.x,target.y,target.z,target:Distance(p.p)/16) or "FAIL")
        end
        print("NAU_TEST",ok,#places)
    end)
    return
end
local app={places=places,byid=byid,channel=channel}
hook.Add("InitPostEntity","NAU.Pukou.Predict",function()
    timer.Simple(.32,function()shape(LocalPlayer())end)
end)
hook.Add("OnPlayerChangedTeam","NAU.Pukou.Predict",function(ply)
    if ply==LocalPlayer() then timer.Simple(.26,function()shape(ply)end) end
end)
include("nau_pukou/flight.lua")(app)
include("nau_pukou/guide.lua")(app)

