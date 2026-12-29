-- A measured, north-up locator from the same metric mesh cache as the surroundings.
return function(A)
    local ink=Color(22,40,38)
    local ivory=Color(248,246,236)
    local quiet=Color(154,177,164)
    local number=Color(228,184,111)
    local fade=Color(15,31,30,199)
    local accent=Color(191,91,53)
    local green=Color(47,87,77)
    local dark=Color(16,34,33,244)
    local maptex=Material("nau/atlas")
    local function fonts()
        for _,d in ipairs({{"Title",26,680},{"Name",19,650},{"Line",16,450},{"Tiny",14,500},{"Digit",13,700}})do
            surface.CreateFont("NAU."..d[1],{font="Microsoft YaHei UI",size=math.Round(d[2]*math.Clamp(ScrH()/930,.92,1.28)),weight=d[3],extended=true,antialias=true})
        end
    end
    fonts()
    hook.Add("OnScreenSizeChanged","NAU.Pukou.Fonts",function()
        if IsValid(A.panel) then A.panel:Remove() end
        fonts()
    end)
    local function label(str,sty,x,y,c,ax)
        draw.SimpleText(str,"NAU."..sty,x,y,c,ax or TEXT_ALIGN_LEFT,TEXT_ALIGN_CENTER)
    end
    local function box(c,x,y,w,h,r)
        draw.RoundedBox(r or 4,x,y,w,h,c)
    end
    local function button(parent,x,y,w,h,title,fn)
        local b=vgui.Create("DButton",parent)
        b:SetText("") b:SetPos(x,y) b:SetSize(w,h)
        b.Paint=function(self,r,t)
            box(self:IsHovered() and accent or green,0,0,r,t)
            label(title,"Line",r*.5,t*.5,ivory,TEXT_ALIGN_CENTER)
        end
        b.DoClick=fn
        return b
    end
    local function closest(pos)
        local who,dist
        for _,v in ipairs(A.places) do
            local d=(pos.x-v.p.x)^2+(pos.y-v.p.y)^2
            if not dist or d<dist then who,dist=v,d end
        end
        return who,math.sqrt(dist)/16
    end
    function A:readout(altitude,info,help)
        local w,h=ScrW(),ScrH()
        local p=LocalPlayer()
        local here=self.flight and self.camera or p:GetPos()
        if not here then return end
        local current,metres=closest(here)
        local title=metres<68 and current.title or "浦口校区"
        local direction=(90-p:EyeAngles().y)%360
        local letters={"北","东北","东","东南","南","西南","西","西北"}
        local heading=letters[math.floor((direction+22.5)/45)%8+1]
        local x,y=math.max(17,w*.023),math.max(17,h*.031)
        local ww=math.min(w*.495,math.max(261,w*.184))
        box(fade,x,y,ww,69,5)
        box(number,x+14,y+14,3,41,0)
        label(title,"Name",x+28,y+22,ivory)
        label(heading.."  "..string.format("%03d",math.floor(direction)).."°","Tiny",x+ww-14,y+22,number,TEXT_ALIGN_RIGHT)
        local lower=self.flight and ("航拍   "..math.Round(altitude).." m     "..math.Round(self.speed).." m/s") or ("步行     M  地图      F6  航拍")
        label(lower,"Tiny",x+28,y+48,quiet)
        if info then
            surface.SetFont("NAU.Line")
            local iw=surface.GetTextSize(info)+43
            box(dark,(w-iw)/2,h*.115,iw,42,5)
            label(info,"Line",w/2,h*.115+21,ivory,TEXT_ALIGN_CENTER)
        end
        if help or self.flight then
            local first=self.flight and "WASD  移动     空格 / Ctrl  升降     滚轮  调速     Shift  加速" or "WASD  行走      Shift  跑步      空格  跳跃      F7  晃动强度"
            local second=self.flight and "L  就近落地      F6  回到原位      J  取景      F8  隐藏" or "M  校园导览      J  取景      B  全校鸟瞰      F6  自由航拍      F8  隐藏"
            surface.SetFont("NAU.Tiny")
            local ww2=math.max(surface.GetTextSize(first),surface.GetTextSize(second))+45
            box(fade,(w-ww2)/2,h-y-66,ww2,66,5)
            label(first,"Tiny",w/2,h-y-45,ivory,TEXT_ALIGN_CENTER)
            label(second,"Tiny",w/2,h-y-21,quiet,TEXT_ALIGN_CENTER)
        end
    end
    function A:map()
        if IsValid(self.panel) then self.panel:Remove() return end
        local frame=vgui.Create("DFrame")
        self.panel=frame
        local h=math.min(ScrH()*.914,1390)
        local col=math.Clamp(ScrW()*.223,242,381)
        local w=math.min(ScrW()*.944,h+col)
        local edge=math.min(w-col,h)
        h=edge
        frame:SetSize(w,h)
        frame:Center() frame:MakePopup() frame:SetTitle("") frame:ShowCloseButton(false)
        frame:SetDraggable(false) frame:SetDeleteOnClose(true)
        frame.Paint=function(_,width,height)
            box(dark,0,0,width,height,7)
            label("浦口校园","Title",21,32,ivory)
            label("导览   /   "..#self.places.." 处","Tiny",col-18,33,number,TEXT_ALIGN_RIGHT)
            label("选地点直接步行","Tiny",21,64,quiet)
            label("M  关闭","Tiny",col-18,64,quiet,TEXT_ALIGN_RIGHT)
        end
        local hovered=nil
        local state={zoom=1,x=0,y=0}
        local scroll=vgui.Create("DScrollPanel",frame)
        scroll:SetPos(12,89) scroll:SetSize(col-20,h-160)
        local vbar=scroll:GetVBar()
        vbar:SetWide(5)
        vbar:SetHideButtons(true)
        vbar.Paint=function(_,width,height)box(ink,0,0,width,height,0)end
        vbar.btnGrip.Paint=function(_,width,height)box(quiet,0,0,width,height,3)end
        local last
        local pointers={}
        for n,data in ipairs(self.places)do
            local p=data
            local seq=n
            if last~=p.group then
                last=p.group
                local cap=vgui.Create("DPanel",scroll)
                cap:Dock(TOP) cap:SetTall(36)
                cap.Paint=function(_,x,y)label(p.group,"Tiny",10,20,number)end
            end
            local row=vgui.Create("DButton",scroll)
            row:SetTall(math.Clamp(ScrH()/26,33,49))
            row:Dock(TOP) row:DockMargin(0,0,7,1) row:SetText("")
            row.Paint=function(_,width,height)
                local hot=hovered==seq
                if hot or A.active==p.id then box(hot and green or Color(36,61,56),0,0,width,height) end
                label(string.format("%02d",seq),"Tiny",12,height/2,hot and number or quiet)
                label(p.title,"Line",48,height/2,ivory)
                if hot then label("›","Name",width-12,height/2,number,TEXT_ALIGN_RIGHT)end
            end
            row.OnCursorEntered=function()hovered=seq end
            row.OnCursorExited=function()if hovered==seq then hovered=nil end end
            row.DoClick=function()A:go(p.id)end
            pointers[n]=row
        end
        button(frame,17,h-53,(col-44)*.61,37,"全校鸟瞰",function()frame:Remove()A:fly(true,true)end)
        button(frame,27+(col-44)*.61,h-53,(col-44)*.39,37,"返回",function()frame:Remove()end)
        local map=vgui.Create("DPanel",frame)
        map:SetSize(edge,edge) map:SetPos(col,0)
        map:SetCursor("hand")
        local function screen(point)
            return state.x+edge*state.zoom*(.5+point.x/28416),state.y+edge*state.zoom*(.5-point.y/28416)
        end
        local function project(mx,my)
            local best,d=nil,15*15
            for i,p in ipairs(A.places) do
                local x,y=screen(p.p)
                local r=(x-mx)^2+(y-my)^2
                if r<d then d=r best=i end
            end
            return best
        end
        local function constrain()
            state.x=math.Clamp(state.x,edge*(1-state.zoom),0)
            state.y=math.Clamp(state.y,edge*(1-state.zoom),0)
        end
        map.OnMouseWheeled=function(m,delta)
            local x,y=m:CursorPos()
            local before=state.zoom
            state.zoom=math.Clamp(before*1.315^delta,1,5.9)
            state.x=x+(state.x-x)*state.zoom/before
            state.y=y+(state.y-y)*state.zoom/before
            constrain()
            return true
        end
        map.OnMousePressed=function(m,key)
            if key~=MOUSE_LEFT then return end
            local x,y=m:CursorPos()
            state.drag={x=x,y=y,u=state.x,v=state.y}
            m:MouseCapture(true)
        end
        map.OnMouseReleased=function(m,key)
            if not state.drag then return end
            local x,y=m:CursorPos()
            local small=math.abs(x-state.drag.x)+math.abs(y-state.drag.y)<6
            state.drag=nil m:MouseCapture(false)
            if small then
                local p=project(x,y)
                if p then A:go(A.places[p].id)end
            end
        end
        map.OnCursorExited=function()hovered=nil end
        map.Think=function(m)
            local x,y=m:CursorPos()
            if state.drag then
                state.x=state.drag.u+x-state.drag.x state.y=state.drag.v+y-state.drag.y
                constrain()
            elseif m:IsHovered()then hovered=project(x,y) end
        end
        map.Paint=function(_,width,height)
            surface.SetDrawColor(255,255,255)
            surface.SetMaterial(maptex)
            surface.DrawTexturedRect(state.x,state.y,edge*state.zoom,edge*state.zoom)
            local function marker(i,p,active)
                local x,y=screen(p.p)
                local r=active and 12 or state.zoom>1.72 and 9 or 5
                box(ivory,x-r-2,y-r-2,2*r+4,2*r+4,r+2)
                box(active and accent or green,x-r,y-r,2*r,2*r,r)
                if r>8 then label(tostring(i),"Digit",x,y,ivory,TEXT_ALIGN_CENTER)end
                if active then
                    surface.SetFont("NAU.Name")
                    local ww=surface.GetTextSize(p.title)+36
                    local x1=math.Clamp(x-ww*.5,8,width-ww-8)
                    local y1=math.Clamp(y-58,8,height-42)
                    box(ink,x1,y1,ww,36)
                    label(p.title,"Name",x1+ww*.5,y1+18,ivory,TEXT_ALIGN_CENTER)
                end
            end
            for n,p in ipairs(A.places) do if n~=hovered then marker(n,p,false)end end
            local me=A.flight and A.camera or LocalPlayer():GetPos()
            local x,y=screen(me)
            box(ivory,x-11,y-11,22,22,11) box(accent,x-8,y-8,16,16,8)
            local theta=math.rad(-LocalPlayer():EyeAngles().y)
            local tip={}
            for _,g in ipairs({{21,0},{12,-5},{12,5}})do
                table.insert(tip,{x=x+g[1]*math.cos(theta)-g[2]*math.sin(theta),y=y+g[1]*math.sin(theta)+g[2]*math.cos(theta)})
            end
            draw.NoTexture() surface.SetDrawColor(accent) surface.DrawPoly(tip)
            box(fade,16,15,44,44,5) label("北","Name",38,37,ivory,TEXT_ALIGN_CENTER)
            box(fade,16,height-48,231,33,4)
            label("滚轮缩放     拖动地图     点击前往","Tiny",28,height-32,ivory)
            local scale=state.zoom>2.5 and 50 or 200
            local line=scale/1776*width*state.zoom
            surface.SetDrawColor(ink)
            surface.DrawRect(width-20-line,height-21,line,3)
            label(tostring(scale).." m","Tiny",width-20,height-35,ink,TEXT_ALIGN_RIGHT)
            if hovered then marker(hovered,A.places[hovered],true) end
        end
        frame.OnKeyCodePressed=function(p,key)
            if key==KEY_ESCAPE then p:Remove() gui.HideGameUI()end
        end
        frame.OnRemove=function()A.panel=nil end
    end
end

