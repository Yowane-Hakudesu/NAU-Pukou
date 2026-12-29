-- Temporary QA only; never included in release.
if game.GetMap()~="gm_nau_pukou" or not game.SinglePlayer() then return end
local root="nau_temp_check_1229"
if not file.Exists(root.."/armed.txt","DATA") then return end
local spec=util.JSONToTable(file.Read(root.."/views.txt","DATA") or "",true,true) or {}
local log=root.."/"..(SERVER and "server" or "client")..".txt"
local function report(s)
 file.Append(log,string.format("%.2f ",SysTime())..s.."\n")
 print("NAUQA",s)
end
file.Write(log,"begin\n")
hook.Add("OnLuaError","Nau.Test.Report",function(err,realm)report("ERROR "..tostring(err).." "..tostring(realm))end)
local function pt(t)return Vector(t[1],t[2],t[3])end
local function measure(p)
 local mn,mx=p:GetHull()
 report("Gamemode "..engine.ActiveGamemode().." scale "..p:GetModelScale().." feet "..tostring(p:GetPos()).." eye "..tostring(p:EyePos()).." view "..tostring(p:GetViewOffset()).." hull "..tostring(mn).." "..tostring(mx).." grounded "..tostring(p:OnGround()))
 report("walk "..p:GetWalkSpeed().." run "..p:GetRunSpeed().." jump "..p:GetJumpPower().." gravity "..p:GetGravity().." step "..p:GetStepSize())
 for _,id in ipairs({"weapon_physgun","weapon_pistol","gmod_tool","weapon_crowbar"})do report(id.." "..tostring(p:HasWeapon(id)))end
 local sta=0
 for e,funcs in pairs(hook.GetTable())do
  for k in pairs(funcs)do if string.find(tostring(k),"NAU.Pukou",1,true)then sta=sta+1 end end
 end
 report("legacy hooks "..sta.." spawn weapons "..GetConVar("sbox_weapons"):GetString())
end
local function segments(p)
 if not spec.probe then return end
 local f=file.Open(root.."/probes.dat","rb","DATA")
 if not f then report("ERROR No segments")return end
 local count=math.floor(f:Size()/24)
 local method={filter=p,mask=MASK_PLAYERSOLID}
 local out={}
 local j=0
 local function test()
  local endat=math.min(j+3200,count)
  while j<endat do
   j=j+1
   method.start=Vector(f:ReadFloat(),f:ReadFloat(),f:ReadFloat())
   method.endpos=Vector(f:ReadFloat(),f:ReadFloat(),f:ReadFloat())
   local r=util.TraceLine(method)
   if not r.Hit and not r.StartSolid then out[#out+1]=tostring(j)end
  end
  if j<count then timer.Simple(.02,test) return end
  f:Close()
  report("intersections "..count.." missed "..#out)
  out[#out+1]="total "..count
  file.Write(root.."/proberesults.txt",table.concat(out,"\n"))
 end
 timer.Simple(1.9,test)
end
local function audit(p)
 segments(p)
 local function check(q)
  local tr=util.TraceHull({start=q,endpos=q-Vector(0,0,38),mins=Vector(-16,-16,0),maxs=Vector(16,16,72),filter=p,mask=MASK_PLAYERSOLID})
  report("start "..tostring(q).." hit "..tostring(tr.HitPos).." safe "..tostring(not tr.StartSolid and tr.Hit and tr.HitNormal.z>.7))
 end
 for _,e in ipairs(ents.FindByClass("info_player_start"))do check(e:GetPos())end
 local rows={}
 for _,q in ipairs(spec.traces or {})do
  local r={start=pt(q[2]),endpos=pt(q[3]),filter=p,mask=q[6] or MASK_PLAYERSOLID}
  local tr
  if q[4]then
   r.mins=pt(q[4])r.maxs=pt(q[5])
   tr=util.TraceHull(r)
  else
   tr=util.TraceLine(r)
  end
  local lab=q[1]
  rows[#rows+1]={lab,tr.Hit,tr.StartSolid,tr.AllSolid,tr.Fraction,tr.HitPos.x,tr.HitPos.y,tr.HitPos.z,tr.HitNormal.x,tr.HitNormal.y,tr.HitNormal.z,tr.HitBox or -1,tr.HitTexture or ""}
 end
 file.Write(root.."/traces.txt",util.TableToJSON(rows))
 report("trace count "..#rows)
end
if SERVER then
 AddCSLuaFile()
 local done=false
 local budget=220
 for _,q in ipairs(spec.views or {})do budget=budget+(q[5]or 1)+1.38 end
 local untilTime=SysTime()+math.min(1210,math.max(482,budget))
 hook.Add("Think","Nau.Test.Watch",function()
  if done then return end
  if SysTime()>untilTime or file.Exists(root.."/done.txt","DATA")then
   done=true report("concluding")
   timer.Simple(1,function()engine.CloseServer()end)
  end
 end)
 hook.Add("PlayerSpawnedProp","Nau.Test.Prop",function(p,mdl,e)report("Spawned "..mdl.." valid "..tostring(IsValid(e)).." scale "..e:GetModelScale())end)
 hook.Add("EntityFireBullets","Nau.Test.Fire",function(p)report("shot from "..p:GetClass())end)
 local duck=0
 local shoot=false
 local walk=0
 local after=0
 -- In-engine developer regression, Sandbox stock Jeep, W and handbrake.
 -- No changes to player state, velocity, physics or steering during the run.
 local ride=nil
 local function parked()
  if not ride then return end
  local k=ride
  ride=nil
  if IsValid(k.p) and k.p:InVehicle() then k.p:ExitVehicle() end
  if IsValid(k.car) then k.car:Remove() end
 end
 local function drive(p,q)
  local jeep=list.GetEntry("Vehicles","Jeep")
  if not jeep then report("drive no jeep") return end
  local car=ents.Create(jeep.Class)
  if not IsValid(car) then report("drive invalid "..jeep.Class)return end
  local a=pt(q[7][1])
  local v=pt(q[7][2])-a
  v.z=0
  local d=v:Length()
  v:Normalize()
  local angle=v:Angle()
  local yaw=angle.y+(q[7][3]or -90)
  car:SetModel(jeep.Model)
  for k,h in pairs(jeep.KeyValues) do car:SetKeyValue(k,h) end
  car:SetPos(a+Vector(0,0,44))
  car:SetAngles(Angle(0,yaw,0))
  car:SetCreator(p)
  car:Spawn()
  car:Activate()
  if car.SetVehicleClass then car:SetVehicleClass("Jeep")end
  car.VehicleName="Jeep"
  p:SetMoveType(MOVETYPE_WALK)
  p:SetPos(a+Vector(0,0,156))
  p:SetEyeAngles(angle)
  ride={p=p,car=car,a=a,v=v,n=Vector(-v.y,v.x,0),d=d,s=CurTime(),next=0,k=q[1],done=false}
  report("drive "..q[1].." begin "..jeep.Class.." scale "..car:GetModelScale().." length "..d.." angle "..yaw.." hull "..tostring(car:OBBMins()).." "..tostring(car:OBBMaxs()))
  timer.Simple(.47,function()
   if ride and ride.car==car and IsValid(car) and IsValid(p)then
    p:EnterVehicle(car)
    report("drive "..q[1].." entered "..tostring(p:InVehicle()).." pos "..tostring(car:GetPos()))
   end
  end)
 end
 hook.Add("StartCommand","Nau.Test.StockVehicle",function(p,cmd)
  local o=ride
  if not o or p~=o.p or not IsValid(o.car) or not p:InVehicle()then return end
  local now=CurTime()-o.s
  local delta=o.car:GetPos()-o.a
  local m=delta:Dot(o.v)
  local lateral=delta:Dot(o.n)
  local speed=o.car:GetVelocity():Length()
  local over=m>=o.d
  if not o.done and (over or math.abs(lateral)>112 or m< -106)then
   o.done=true
   report(string.format("drive %s %s time %.2f dist %.2f side %.2f speed %.1f",o.k,over and "pass" or "drift",now,m,lateral,speed))
  end
  if now>o.next then
   o.next=now+.145
   report(string.format("jeep %s %.2f %.2f %.2f %.2f %.2f %.2f",o.k,now,m,lateral,delta.z,speed,o.car:GetAngles().y))
  end
  cmd:ClearMovement()
  if now<.889 or o.done then
   cmd:SetButtons(IN_JUMP)
  elseif speed>(spec.cruise or 472)then
   cmd:SetButtons(0)
  else
   cmd:SetForwardMove(400)
   cmd:SetButtons(IN_FORWARD)
  end
 end)
 hook.Add("StartCommand","Nau.Test.Input",function(p,cmd)
  if CurTime()<duck then cmd:SetButtons(bit.bor(cmd:GetButtons(),IN_DUCK))end
  if shoot then cmd:SetButtons(bit.bor(cmd:GetButtons(),IN_ATTACK))shoot=false end
  if CurTime()<walk and CurTime()>after then cmd:SetForwardMove(400)cmd:SetButtons(bit.bor(cmd:GetButtons(),IN_FORWARD))end
 end)
 concommand.Add("nau_qa_1229",function(p,cmd,args)
  if not IsValid(p) or not p:IsListenServerHost()then return end
  if args[1]=="start"then
   if spec.crc then
    local bytes=file.Read("maps/gm_nau_pukou.bsp","GAME")
    report("mapcrc "..tostring(bytes and util.CRC(bytes)).." expected "..tostring(spec.crc))
   end
   measure(p)audit(p)
   p:SetEyeAngles(Angle(0,170,0)) p:SelectWeapon("weapon_pistol")
   if spec.health then
    for i,m in ipairs(spec.health) do
     local q=pt(m[2])
     local e=ents.Create(m[3]or "prop_physics")
     if IsValid(e)then
      if m[4]then e:SetModel(m[4])end
      e:SetPos(q)
      e:Spawn()
      e:Activate()
      local phys=e:GetPhysicsObject()
      if IsValid(phys)then
       phys:Wake()
       if m[5]then phys:SetVelocity(pt(m[5]))end
      end
      report("native "..m[1].." start "..tostring(q).." size "..tostring(e:GetModelScale()).." body "..tostring(e:OBBMins()).." "..tostring(e:OBBMaxs()))
      timer.Simple(3.05,function()
       if IsValid(e)then
        report("native "..m[1].." end "..tostring(e:GetPos()).." scale "..e:GetModelScale().." velocity "..tostring(e:GetVelocity()).." grounded "..tostring(e:OnGround()))
        e:Remove()
       else report("native "..m[1].." missing")end
      end)
     else report("native "..m[1].." spawn failed")end
    end
   end
  elseif args[1]=="duck"then duck=CurTime()+1.3
  elseif args[1]=="fire"then shoot=true
  elseif args[1]=="tool"then p:SelectWeapon("gmod_tool")
  elseif args[1]=="phys"then p:SelectWeapon("weapon_physgun")p:SetEyeAngles(Angle(32,350,0))
  elseif args[1]=="walk"then p:SetEyeAngles(Angle(0,170,0)) walk=CurTime()+.44
  elseif args[1]=="fly"then
   local i=tonumber(args[2])
   local q=spec.views[i]
   parked()
   if q[7] then drive(p,q) return end
   if not spec.hud and (i==1 or spec.cubemap) then
    if not p:HasWeapon("gmod_camera") then p:Give("gmod_camera") end
    if not IsValid(p:GetActiveWeapon()) or p:GetActiveWeapon():GetClass()~="gmod_camera" then p:SelectWeapon("gmod_camera") end
    if spec.cubemap then p:DrawViewModel(false) end
   end
   p:SetMoveType(MOVETYPE_NOCLIP)
   p:SetPos(pt(q[2])-Vector(0,0,64))
   p:SetEyeAngles(Angle(q[3],q[4],0))
   if q[6]and q[6]>0 then
    p:SetMoveType(MOVETYPE_WALK)
    after=CurTime()+.36 walk=after+q[6]
    timer.Simple(.3,function()report(q[1].." walk from "..tostring(p:GetPos()).." floor "..tostring(p:OnGround()))end)
    timer.Simple(q[6]+.56,function()report(q[1].." walk to "..tostring(p:GetPos()).." floor "..tostring(p:OnGround()))end)
   end
  end
 end)
 return
end
local function qa(...)RunConsoleCommand("nau_qa_1229",...)end
local work={{3.4,"spawn",function()qa("start")end}}
if spec.gameplay then
 for k,v in ipairs({
  {.82,"fired",function()qa("fire")end},
  {.71,"crouch",function()qa("duck")end},
  {1.5,"tool",function()qa("tool")end},
  {1.2,"physgun",function()qa("phys")end},
  {1.3,"crate",function()RunConsoleCommand("gm_spawn","models/props_c17/oildrum001.mdl")end},
  {1.3,"walking",function()qa("walk")end}
 })do work[#work+1]=v end
end
for j,t in ipairs(spec.views or {})do
 local index=j
 work[#work+1]={t[5]or 1,t[1],function()qa("fly",tostring(index))end,index}
end
local i,step,due,n=1,0,0,0
local free=false
local tickset,prev={},nil
local origin=0
local rawcapture=nil
local skipCube=false
local function light_test(key)
 skipCube=false
 if spec.lakeqa and string.match(key,"^reflect_") then
  if string.match(key,"^reflect_on_0$") then RunConsoleCommand("nau_reflections","1") end
  if string.match(key,"^reflect_off_0$") then RunConsoleCommand("nau_reflections","0") end
  if string.match(key,"^reflect_back_0$") then RunConsoleCommand("nau_reflections","1") end
  timer.Simple(.693,function()
   local z=Material("nau/surface")
   report(key.." primary "..tostring(z:GetInt("$forcecheap")).." hdr "..tostring(render.GetHDREnabled()).." multiplier "..tostring(z:GetVector("$reflecttint")))
  end)
 end
 if not spec.compare then return end
 local m=Material("nau/surface")
 local choice=spec.compare[key]
 if choice then
  skipCube=choice[1]==1
  m:SetVector("$reflecttint",Vector(choice[2],choice[3],choice[4]))
  m:SetInt("$forcecheap",choice[5] or 0)
  report(key.." water "..tostring(m:GetVector("$reflecttint")).." cost "..tostring(m:GetInt("$forcecheap")))
 end
end
if spec.cubemap then
 hook.Add("RenderScene","NAU.Test.Reflections",function(pos,ang,fov)
  local task=work[i]
  if skipCube or not task or not task[4] or step~=i then return end
  local q=spec.views[task[4]]
  local side=math.min(ScrW(),ScrH(),spec.width)
  render.RenderView({origin=pt(q[2]),angles=Angle(q[3],q[4],0),x=0,y=0,w=side,h=side,aspectratio=1,fov=90,drawviewmodel=false,drawhud=false,dopostprocess=false})
  if n>=5 and SysTime()>=due then
   rawcapture=render.Capture({format="jpg",quality=99,x=0,y=0,w=side,h=side})
  end
  return true
 end)
end
hook.Add("InitPostEntity","NAU.Test.Load",function()
 if gui.IsGameUIVisible() then gui.HideGameUI()end
 for _,key in ipairs({'fps_max','engine_no_focus_sleep','mat_queue_mode','mat_antialias','r_WaterDrawReflection','r_waterforceexpensive','r_waterforcereflectentities','r_lod','r_rootlod','r_occlusion','r_propsmaxdist','cl_detaildist','r_drawstaticprops','mat_hdr_level','r_3dsky','r_farz'})do
  local cv=GetConVar(key) if cv then report(key..' '..cv:GetString()) end
 end
 report('viewport '..ScrW()..' x '..ScrH()..' focus '..tostring(system.HasFocus()))
end)
hook.Add("InputMouseApply","NAU.Test.Camera",function() return true end)
 hook.Add("PreDrawHUD","Nau.Test.Hide",function()if free then return true end end)
hook.Add("HUDShouldDraw","Nau.Test.Clean",function()if free then return false end end)
hook.Add("PreDrawViewModel","Nau.Test.NoGun",function()if free then return true end end)
hook.Add("PostRender","Nau.Test.Capture",function()
 local p=LocalPlayer()
 if not IsValid(p)or not p:Alive()or not work[i]then return end
 local t=SysTime()
 if prev and prev>origin+.46 then tickset[#tickset+1]=t-prev end
 prev=t
 n=n+1
 if n<(spec.cubemap and 6 or 8) then return end
 if gui.IsGameUIVisible()then gui.HideGameUI()return end
 local r=work[i]
 if step<i then
  rawcapture=nil
  light_test(r[2])
  free=r[4]and not spec.hud
  tickset={} origin=t step=i due=t+r[1] n=0 r[3]()return
 end
 if t<due then return end
 if #tickset>=4 then
  local total=0
  table.sort(tickset)
  for k,dt in ipairs(tickset)do total=total+dt end
  local sz=#tickset
  report(string.format("timing %s %d frames %.3f fps %.3f mid %.3f p90",r[2],sz,sz/total,1000*tickset[math.ceil(sz*.5)],1000*tickset[math.ceil(sz*.9)]))
 end
 local data
 if spec.cubemap and r[4] and not skipCube then data=rawcapture else data=render.Capture({format="jpg",quality=98,x=0,y=0,w=ScrW(),h=ScrH()}) end
 if not data then return end
 file.Write(root.."/"..r[2]..".jpg",data)
 local w=p:GetActiveWeapon()
 report("focus "..r[2].." "..tostring(system.HasFocus()))
 report(r[2].." "..tostring(IsValid(w) and w:GetClass()).." "..tostring(IsValid(w)and w:Clip1()).." eye "..tostring(p:EyePos()).." "..tostring(p:EyeAngles()).." fps "..math.Round(1/math.max(.00001,RealFrameTime())))
 i=i+1
 if not work[i]then report("COMPLETE")file.Write(root.."/done.txt","done")end
end)
