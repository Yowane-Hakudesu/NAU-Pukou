-- Camera and controls, local to gm_nau_pukou. Mouse look remains native.
return function(A)
    local pre="NAU.Pukou."
    local vel=Vector()
    local altitude=0
    local phase,blend,motion,sway,lean=0,0,0,0,0
    local previousYaw
    local speed=30
    local held={}
    local noteUntil=0
    local noteText=""
    local helpUntil=RealTime()+18
    A.hud=true
    A.bob=1
    A.view=true
    A.speed=speed
    A.active=3
    function A:note(s)
        noteUntil=RealTime()+2.45
        noteText=s
    end
    local function focus()
        local ply=LocalPlayer()
        return IsValid(ply) and ply:Alive() and ply:GetViewEntity()==ply and not ply:InVehicle()
    end
    local function blocked()
        return gui.IsGameUIVisible() or gui.IsConsoleVisible() or vgui.CursorVisible() or chat.IsTextEntryOpen and chat.IsTextEntryOpen() or not system.HasFocus() or IsValid(A.panel)
    end
    local function reset()
        vel=Vector()
        motion,blend,phase,sway,lean=0,0,0,0,0
        previousYaw=nil
    end
    function A:fly(on,overhead)
        local p=LocalPlayer()
        if not focus() then return end
        reset()
        if on and not self.flight then self.restAngle=p:EyeAngles() end
        self.photoLens=nil
        self.flight=on
        self.landscape=on and overhead or false
        if on then
            self.camera=Vector(p:EyePos())
            self.view=true
            if overhead then
                self.camera=Vector(5950,-10040,14100)
                p:SetEyeAngles((Vector(-370,-3440,100)-self.camera):Angle())
            end
            altitude=self.camera.z/16
            self:note(overhead and "全校鸟瞰" or "自由航拍")
        else
            self.camera=nil
            if self.restAngle and not self.transfer then p:SetEyeAngles(self.restAngle) end
            self.restAngle=nil
            self:note("第一人称步行")
        end
    end
    function A:go(id)
        if not focus() then return end
        if id==0 and not self.flight then return end
        if IsValid(self.panel) then self.panel:Remove() end
        net.Start(self.channel)
        net.WriteUInt(id,10)
        if id==0 then
            net.WriteInt(math.Round(self.camera.x),16)
            net.WriteInt(math.Round(self.camera.y),16)
        end
        net.SendToServer()
    end
    net.Receive(A.channel,function()
        local ok=net.ReadBool()
        local id=net.ReadUInt(10)
        if not ok then A:note("附近没有合适的落脚点，请移到路面上方") return end
        A.transfer=true
        A:fly(false)
        A.transfer=false
        if id==0 then
            local ply=LocalPlayer()
            ply:SetEyeAngles(Angle(0,ply:EyeAngles().y,0))
        end
        A.active=id
        A:note(id==0 and "已安全落地" or A.byid[id].title)
    end)
    function A:toggleMotion()
        self.bob=self.bob==1 and 0 or self.bob==0 and .42 or 1
        self:note(self.bob==0 and "镜头晃动已关闭" or self.bob<1 and "轻微晃动" or "自然步行晃动")
    end
    function A:toggleHUD()
        self.hud=not self.hud
        if self.hud then helpUntil=RealTime()+10 end
    end
    local album=include("nau_pukou/album.lua")
    local shot=0
    function A:photo(id)
        if not focus() then return end
        if id and not album[id] then return end
        shot=id or shot%#album+1
        local v=album[shot]
        self:fly(true)
        self.camera=Vector(v.p)
        self.photoLens=v.fov
        altitude=v.p.z/16
        LocalPlayer():SetEyeAngles(v.a)
        self:note(string.format("%02d / %02d    %s",shot,#album,v.title))
    end
    local shortcuts={
        [KEY_J]=function()A:photo()end,
        [KEY_F6]=function()A:fly(not A.flight)end,
        [KEY_F7]=function()A:toggleMotion()end,
        [KEY_F8]=function()A:toggleHUD()end,
        [KEY_M]=function()A:map()end,
        [KEY_B]=function()A:fly(true,true)end,
        [KEY_L]=function()if A.flight then A:go(0)end end
    }
    hook.Add("Think",pre.."Controls",function()
        local lock=blocked()
        for code,fn in pairs(shortcuts)do
            local down=input.IsKeyDown(code)
            if down and not held[code] and focus() and not gui.IsGameUIVisible() and not gui.IsConsoleVisible() then
                if code==KEY_M and IsValid(A.panel) and not A.inSearch then A.panel:Remove()
                elseif not lock then fn() end
            end
            held[code]=down
        end
        if not focus() then A.flight=false A.camera=nil reset() return end
        local ply=LocalPlayer()
        local dt=math.min(RealFrameTime(),.0625)
        if A.flight then
            if lock then vel=Vector() return end
            local aim=ply:EyeAngles()
            local dir=Vector()
            local function pressed(k)return input.IsKeyDown(k) and 1 or 0 end
            dir=dir+aim:Forward()*(pressed(KEY_W)-pressed(KEY_S))
            dir=dir+aim:Right()*(pressed(KEY_D)-pressed(KEY_A))
            dir.z=dir.z+pressed(KEY_SPACE)-pressed(KEY_LCONTROL)
            local mult=input.IsKeyDown(KEY_LSHIFT) and 3.7 or input.IsKeyDown(KEY_LALT) and .18 or 1.
            local desired=dir:GetNormalized()*(A.speed*16*mult)
            if dir:LengthSqr()>.01 then A.photoLens=nil end
            vel=LerpVector(1-math.exp(-10.25*dt),vel,desired)
            A.camera=A.camera+vel*dt
            A.camera.x=math.Clamp(A.camera.x,-14140,14140)
            A.camera.y=math.Clamp(A.camera.y,-14140,14140)
            A.camera.z=math.Clamp(A.camera.z,-183,14270)
            if A.camera.z<1010 and vel:LengthSqr()>.002 then
                local floor=util.TraceLine({start=Vector(A.camera.x,A.camera.y,1350),endpos=Vector(A.camera.x,A.camera.y,-310),mask=MASK_SOLID_BRUSHONLY,filter=ply})
                if floor.Hit and not floor.HitSky then A.camera.z=math.max(A.camera.z,floor.HitPos.z+5.6) end
            end
            altitude=A.camera.z/16
            return
        end
        local speed2=ply:GetVelocity():Length2D()
        local grounded=ply:OnGround() and ply:GetMoveType()==MOVETYPE_WALK
        local target=(grounded and not IsValid(A.panel) and speed2>2 and A.view) and math.Clamp(speed2/34,0,1.35) or 0
        blend=Lerp(1-math.exp(-12*dt),blend,target)
        motion=Lerp(1-math.exp(-15*dt),motion,A.bob)
        if target>0 then phase=(phase+dt*(.596+math.min(speed2/83,1)*.818)*math.pi*2)%(math.pi*2) end
        local ang=ply:EyeAngles()
        local right=math.Clamp(ply:GetVelocity():Dot(ang:Right())/52,-1,1)
        local turn=math.Clamp(math.AngleDifference(ang.y,previousYaw or ang.y)/math.max(dt,.001)*.0023,-.46,.46)
        sway=Lerp(1-math.exp(-9*dt),sway,right)
        lean=Lerp(1-math.exp(-11*dt),lean,turn)
        previousYaw=ang.y
    end)
    hook.Add("PlayerBindPress",pre.."Speed",function(ply,bind,pressed)
        if not A.flight or not focus() then return end
        if bind:find("invnext",1,true) or bind:find("invprev",1,true) then
            if pressed and not blocked() then
                A.speed=math.Clamp(A.speed*(bind:find("invprev",1,true) and 1.238 or 1/1.238),2,126)
            end
            return true
        end
    end)
    hook.Add("CreateMove",pre.."FreeLook",function(cmd)
        if (A.flight or IsValid(A.panel)) and focus() then
            cmd:ClearMovement()
            cmd:ClearButtons()
        end
    end)
    hook.Add("CalcView",pre.."Photograph",function(ply,pos,ang,fov,near,far)
        if not A.view or not focus() then return end
        if A.flight and A.camera then
            return {origin=A.camera,angles=ang,fov=A.photoLens or A.landscape and 86 or math.Clamp(fov,65,97),drawviewer=false,znear=1.1,zfar=51000}
        end
        local a=Angle(ang.p,ang.y,ang.r)
        local p=Vector(pos)
        local w=motion*blend
        if w>.0001 then
            -- Distance-dependent left/right shifts paired with the two footfalls.
            p=p+Angle(0,a.y,0):Right()*(math.sin(phase)*.416*w)
            p.z=p.z+(-math.cos(phase*2)*.447+math.sin(phase*4+.16)*.065)*w
            a.p=a.p+math.sin(phase*2-.38)*.29*w
            a.y=a.y+.193*math.sin(phase+.34)*w
            a.r=a.r+(.546*math.sin(phase-.21)-sway*.688-lean)*w
        end
        return {origin=p,angles=a,fov=fov,drawviewer=false,znear=.92,zfar=51000}
    end)
    hook.Add("DrawPhysgunBeam",pre.."CleanLens",function(ply)
        if A.view and ply==LocalPlayer() and focus() then return false end
    end)
    hook.Add("PreDrawViewModel",pre.."Hands",function()
        if A.view and focus() then return true end
    end)
    hook.Add("HUDShouldDraw",pre.."Quiet",function(name)
        if not A.view or not focus() then return end
        if name=="CHudCrosshair" or name=="CHudHealth" or name=="CHudBattery" or name=="CHudAmmo" or name=="CHudSecondaryAmmo" or name=="CHudWeaponSelection" or name=="CHudSuitPower" then return false end
    end)
    hook.Add("HUDPaint",pre.."Readout",function()
        if not A.view or not A.hud or not focus() or IsValid(A.panel) or not A.readout then return end
        A:readout(altitude,(RealTime()<noteUntil) and noteText or nil,RealTime()<helpUntil)
    end)
    concommand.Add("nau_fly",function() A:fly(not A.flight) end)
    concommand.Add("nau_overview",function() A:fly(true,true) end)
    concommand.Add("nau_land",function() A:go(0) end)
    concommand.Add("nau_bob",function(_,_,args)
        if tonumber(args[1]) then A.bob=math.Clamp(tonumber(args[1]),0,1) else A:toggleMotion() end
    end)
    concommand.Add("nau_hud",function() A:toggleHUD() end)
    concommand.Add("nau_photo",function(_,_,args) A:photo(tonumber(args[1])) end)
    concommand.Add("nau_map",function() A:map() end)
    concommand.Add("nau_go",function(_,_,args)
        local id=tonumber(args[1])
        if A.byid[id] then A:go(id) end
    end)
    concommand.Add("nau_view",function()
        if A.flight then A:fly(false) end
        A.view=not A.view
        if A.view then helpUntil=RealTime()+8 end
    end)
end

