-- NAU | secondary pools. One live planar view on the closest visible water level.
-- Other water keeps its own normal animation and local reflection environment.
if game.GetMap() ~= "gm_nau_pukou" then return end
if SERVER then
    AddCSLuaFile()
    AddCSLuaFile("nau_pukou/water_data.lua")
    return
end
local lakes = include("nau_pukou/water_data.lua")
local prefix="NAU.Reservoir."
local up = Vector(0,0,1)
local s = Vector(1,0,0)
local t = Vector(0,-1,0)
local mirrors={}
local busy=false
local active,eye,reflected,viewFrame=nil,nil,nil,-1
-- Local environment probes and normal maps are the default. This skips
-- both the engine's extra lake pass and nested RenderView on smaller ponds.
-- nau_reflections 1 restores the full live pass for this map only.
local on=false
local matTable={}
local function surface(pool)
    if pool.mesh then return pool.mesh end
    local mat=matTable[pool.kind]
    if not mat then
        mat=Material("nau/level_"..pool.kind)
        matTable[pool.kind]=mat
    end
    local model=Mesh(mat)
    local coords=pool.points
    local indices=pool.tris
    local level=pool.z+.108
    local unit=1/pool.span
    mesh.Begin(model,MATERIAL_TRIANGLES,#indices/3)
    for i=1,#indices,3 do
        for j=2,0,-1 do
            local k=indices[i+j]*2
            local x,y=coords[k-1],coords[k]
            mesh.Position(Vector(x,y,level))
            mesh.Normal(up)
            mesh.TangentS(s)
            mesh.TangentT(t)
            mesh.TexCoord(0,x*unit,-y*unit)
            mesh.TexCoord(1,.5,.5)
            mesh.Color(255,255,255,255)
            mesh.AdvanceVertex()
        end
    end
    mesh.End()
    pool.mesh=model
    pool.mtl=mat
    return model
end
-- A secondary lake should never redraw the entire campus through a wall.
-- Test real interior points of the water triangles. The underlying animated
-- model stays visible even when none need a planar reflection.
local function visible(pool,pos,f)
    local samples=pool.samples
    if not samples then
        samples={}
        pool.samples=samples
        local ti,xy=pool.tris,pool.points
        local step=math.max(1,math.floor(#ti/66))*3
        for i=1,#ti,step do
            local a,b,c=ti[i]*2,ti[i+1]*2,ti[i+2]*2
            local x=(xy[a-1]+xy[b-1]+xy[c-1])/3
            local y=(xy[a]+xy[b]+xy[c])/3
            samples[#samples+1]=Vector(x,y,pool.z+1.2)
        end
    end
    local last=pool.visible
    local now=RealTime()
    if pool.nextCheck and now<pool.nextCheck and pool.observer:DistToSqr(pos)<2500 and pool.dir:Dot(f)>.94 then
        return last
    end
    pool.nextCheck=now+.098
    pool.observer=Vector(pos.x,pos.y,pos.z)
    pool.dir=f
    local method={start=pos,mask=MASK_VISIBLE,filter=LocalPlayer()}
    for _,q in ipairs(samples)do
        local d=q-pos
        local n=d:Length()
        if n<(pool.id==0 and 4200 or 2960) and (f:Dot(d)>n*.39 or n<210) then
            method.endpos=q
            local tr=util.TraceLine(method)
            if not tr.Hit or tr.Fraction>.989 then
                pool.visible=true
                pool.untilTime=now+.265
                return true
            end
        end
    end
    pool.visible=(pool.untilTime or 0)>now
    return pool.visible
end
local function choose(pos,ang)
    local f=ang:Forward()
    local best,score=nil,1e9
    for _,a in pairs(lakes) do
        local h=pos.z-a.z
        -- Reservoir 20 is beyond the map boundary. Only a buried sliver remains.
        if a.id ~= 0 and a.id ~= 20 and h>.55 and h<482 then
            local b=a.box
            local dx=math.Clamp(pos.x,b[1],b[3])-pos.x
            local dy=math.Clamp(pos.y,b[2],b[4])-pos.y
            local d=math.sqrt(dx*dx+dy*dy+h*h)
            if d<2240 then
                local cx,cy=.5*(b[1]+b[3])-pos.x,.5*(b[2]+b[4])-pos.y
                local len=math.sqrt(cx*cx+cy*cy+h*h)
                local radius=.49*math.sqrt((b[3]-b[1])^2+(b[4]-b[2])^2)
                local off=(cx*f.x+cy*f.y-h*f.z)/math.max(len,.001)
                if off>.35 or len<radius*1.4 then
                    local val=d+math.min(344,len)*.14+(1-off)*168
                    if val<score and visible(a,pos,f) then score=val best=a end
                end
            end
        end
    end
    return best
end
local function target()
    local h=512
    local w=1024
    if not reflected then
        reflected=GetRenderTargetEx("nau_lake_reflect_1024",w,h,RT_SIZE_NO_CHANGE,
            MATERIAL_RT_DEPTH_SEPARATE,bit.bor(2,4,8,256),0,IMAGE_FORMAT_RGBA16161616F)
    end
    return reflected
end
local main,cheap=Material("nau/surface"),nil
-- Source's HDR environment lookup has a different intensity range from
-- the planar framebuffer. Set only this map's material on a mode change.
local quality=GetConVar("r_waterforceexpensive")
local realtime=Vector(.713,.827,.878)
local lowHDR=Vector(.0218,.0257,.0274)
local lastHDR=nil
local function primary(simple)
    local dim=render.GetHDREnabled() and (simple or (quality and not quality:GetBool())) or false
    if (cheap==simple and lastHDR==dim) or main:IsError() then return end
    cheap=simple
    lastHDR=dim
    main:SetInt("$forcecheap",simple and 1 or 0)
    main:SetVector("$reflecttint",dim and lowHDR or realtime)
end
local function panorama(pos,ang,fov)
    if busy then return end
    active=nil
    if not IsValid(LocalPlayer()) then return end
    if not on then primary(true) return end
    local lake=lakes[0]
    if lake then
        local near=pos.z<lake.z+6 or (pos.z<lake.z+2800 and visible(lake,pos,ang:Forward()))
        primary(not near)
        if near then return end
    end
    local pool=choose(pos,ang)
    if not pool then return end
    local rt=target()
    if not rt or rt:IsError() then return end
    local z=pool.z
    local level=Vector(pos.x,pos.y,z+z-pos.z)
    local look=Angle(-ang.p,ang.y,-ang.r)
    busy=true
    local clips=render.EnableClipping(true)
    render.PushRenderTarget(rt)
    render.Clear(130,182,211,255,true,true)
    render.PushCustomClipPlane(up,z+.05)
    local ok,err=pcall(render.RenderView,{
        origin=level,angles=look,x=0,y=0,w=rt:Width(),h=rt:Height(),aspectratio=ScrW()/ScrH(),
        znear=4,zfar=23000,fov=fov,drawviewmodel=false,drawhud=false,dopostprocess=false,
        drawmonitors=false,drawviewer=false
    })
    render.PopCustomClipPlane()
    render.PopRenderTarget()
    render.EnableClipping(clips)
    busy=false
    if not ok then
        on=false
        ErrorNoHalt("NAU reservoir surface: "..tostring(err).."\n")
        return
    end
    eye=Vector(pos.x,pos.y,pos.z)
    active=pool
    viewFrame=FrameNumber()
end
hook.Add("RenderScene",prefix.."Scene",panorama)

hook.Add("PreDrawTranslucentRenderables",prefix.."Pass",function(depth,skybox,sky3d)
    if busy or not on or not active or depth or skybox or sky3d then return end
    if viewFrame~=FrameNumber() or EyePos():DistToSqr(eye)>1.25 then return end
    local model=surface(active)
    local mat=active.mtl
    render.UpdateScreenEffectTexture(0)
    mat:SetTexture("$reflecttexture",reflected)
    mat:SetTexture("$refracttexture",render.GetScreenEffectTexture(0))
    render.SetMaterial(mat)
    model:Draw()

end)
hook.Add("ShutDown",prefix.."Release",function()
    primary(false)
    for _,a in pairs(lakes) do
        if a.mesh then a.mesh:Destroy() a.mesh=nil end
    end
end)
concommand.Add("nau_reflections",function(p,c,args)
    on=(args[1]=="1") or (args[1]~="0" and not on)
    chat.AddText(Color(207,231,238),on and "近岸实时倒影已开启" or "近岸改用环境反射")
end)
