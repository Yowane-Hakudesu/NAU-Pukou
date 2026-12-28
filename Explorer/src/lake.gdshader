shader_type spatial;
// The scene texture is taken prior to transparency. It includes the actual
// masonry, embankment, lake bed and reeds. All inputs stay linear here.
render_mode cull_disabled, depth_draw_never, specular_disabled;
#include "res://shared.gdshaderinc"
uniform sampler2D lake_mirror : filter_linear, repeat_disable;
uniform sampler2D background : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D depth_map : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D waves : filter_linear_mipmap_anisotropic, repeat_enable;
uniform int debug_pass=0;
uniform float wave_force=1.;
uniform float local_breeze=1.;
varying vec2 wave_grad;
varying float lake_level;
varying float wind_scale;
uniform float mirror_mix=1.;
uniform float local_trace=1.;
varying flat int basin;
uniform float reflect_gain=1.;
uniform float calm=0.;
uniform float turbidity=1.;
uniform float sun_shine=1.;
uniform vec3 water_body=vec3(.015,.061,.071);
varying float fresnel_weight;
varying float sheen;
varying float sun_disk;
varying float depth_gain;

float border(vec2 st,float fade) {
    vec2 m=min(st,vec2(1.)-st);
    return smoothstep(.0,fade,min(m.x,m.y));
}
float eye_depth(vec2 st,mat4 inv_p){
    float depth=textureLod(depth_map,st,.0).r;
    vec4 t=inv_p*vec4(st*2.-1.,depth,1.);
    return clamp(-t.z/max(t.w,1.e-7),.001,10000.);
}
vec2 rings(vec2 pos,float time){
    vec2 id=floor(pos);
    float h=hash21(id+15.);
    vec2 center=vec2(hash21(id),hash21(id+71.))*.48+.26;
    vec2 d=fract(pos)-center;
    float r=length(d);
    float t=fract(time+h*117.);
    float fade=(1.-smoothstep(.18,.284,r))*(1.-smoothstep(.18,.77,t));
    float z=r-t*.46;
    return d/max(.003,r)*sin(145.*z)*exp(-440.*z*z)*fade*step(h,.693);
}
float fresnel_water(float c){
    // Average of the two Fresnel polarizations for an air/water interface.
    float eta=1.333;
    float t=sqrt(max(0.,1.-(1.-c*c)/(eta*eta)));
    vec2 q=vec2(c-eta*t,eta*c-t)/max(vec2(.0001),vec2(c+eta*t,eta*c+t));
    return clamp(.5*dot(q,q),.02,1.);
}
// k=2pi/L and sigma=sqrt(g*k) for the three longest ripples. A narrow
// lee along the bank leaves coping and ground/water intersections stable.
vec3 gravity_wave(vec2 x,vec2 direction,float k,float amplitude,float phase,float t) {
    float a=dot(x,direction)*k-sqrt(9.81*k)*t+phase;
    return vec3(-direction*k*cos(a),sin(a))*amplitude;
}
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    lake_level=UV2.y;
    basin=int(UV2.x+.5);
    float lee=smoothstep(.026,3.47,UV.x);
    float t=TIME*(.917+.136*wetness);
    float strength=local_breeze*wave_force*UV.y*(1.+.25*wetness);
    vec3 wave=gravity_wave(world.xz,vec2(.96152,.27472),.7541,.0145,.21,t);
    wave+=gravity_wave(world.xz,vec2(.76224,-.64730),1.0774,.0093,1.41,t);
    wave+=gravity_wave(world.xz,vec2(.468,.8837),1.5561,.0062,3.7,t);
    wave+=gravity_wave(world.xz,vec2(-.62,.7846),.6016,.0049,2.729,t);
    wave*=lee*strength;
    wave_grad=wave.xy;
    VERTEX.y+=wave.z;
    world.y+=wave.z;
    wind_scale=strength*mix(.63,1.,lee);
}
// Fallback for other visible water levels. March from the surface into the
// opaque depth buffer, reject discontinuities, resolve to a sub-texel hit.
// RGB remains in scene-linear HDR. Off-screen rays return to the sky probe.
vec4 shore_trace(vec3 start,vec3 ray,mat4 projection,mat4 inverse_projection,float extent) {
    float reach=clamp(extent*.062,.31,8.9);
    float last=.0;
    float front=.0;
    vec4 miss=vec4(0.);
    for(int i=0;i<15;i++) {
        float step_distance=reach*(exp2(.442*float(i+1))-1.);
        vec3 at=start+ray*step_distance;
        if(at.z>=-.12) break;
        vec4 clip=projection*vec4(at,1.);
        vec2 p=.5+.5*clip.xy/clip.w;
        if(any(lessThanEqual(p,vec2(.001))) || any(greaterThanEqual(p,vec2(.999)))) break;
        float depth=eye_depth(p,inverse_projection);
        float delta=-at.z-depth;
        if(delta>.010 && front<0.) {
            float lo=last;
            float hi=step_distance;
            for(int j=0;j<4;j++) {
                float mid_dist=.5*(lo+hi);
                vec3 test=start+ray*mid_dist;
                vec4 q=projection*vec4(test,1.);
                vec2 u=.5+.5*q.xy/q.w;
                if(-test.z>eye_depth(u,inverse_projection)) hi=mid_dist;
                else lo=mid_dist;
            }
            vec3 hit=start+ray*hi;
            vec4 q=projection*vec4(hit,1.);
            vec2 u=.5+.5*q.xy/q.w;
            float err=abs(-hit.z-eye_depth(u,inverse_projection));
            float width=.088+.022*hi+.005*extent;
            float valid=border(u,.052)*(1.-smoothstep(width,3.*width,err));
            valid*=smoothstep(.108,.434,hi)*(1.-smoothstep(89.,412.,hi));
            return vec4(textureLod(background,u,0.).rgb,valid);
        }
        last=step_distance;
        front=delta;
        if(step_distance>315.) break;
    }
    return miss;
}
// Type numbers in UV2.x come from the original water polygons in water_grid.py.
vec4 optics(int k) {
    if(k==1) return vec4(.020,.074,.055,1.27); // tree-lined
    if(k==2) return vec4(.028,.083,.048,1.49); // lotus
    if(k==3) return vec4(.022,.094,.089,.89);  // flowing channel
    if(k==4) return vec4(.018,.105,.138,.67);  // tile-lined moat
    if(k==5) return vec4(.012,.046,.055,1.36); // stone mirror
    if(k==6) return vec4(.025,.080,.049,1.08); // lily terrace
    return vec4(.015,.065,.075,1.02);
}
void fragment() {
    vec4 basin_optics=optics(basin);
    vec3 eye=CAMERA_POSITION_WORLD;
    vec3 v=normalize(eye-world);
    float d=length(eye-world);
    float facing=clamp(abs(v.y),.003,1.);
    vec2 uv=SCREEN_UV;
    float zsurf=-VERTEX.z;
    float zback=eye_depth(uv,INV_PROJECTION_MATRIX);
    float thick=max(0.,(zback-zsurf)*d/max(.001,zsurf));
    float submerged=thick*facing;
    float edge=smoothstep(.002,.145,submerged);
    float time=TIME*(1.+.73*wetness)*mix(1.,.71,calm);
    vec2 xz=world.xz;
    if (basin==3) xz+=vec2(.024,-.219)*TIME;
    if (basin>=4) xz*=1.61;
    vec4 a=texture(waves,xz/17.2+vec2(-.0164,.0035)*time)-.5;
    vec4 b=texture(waves,xz/6.89+vec2(.024,-.0101)*time)-.5;
    vec4 c=texture(waves,xz.yx/3.127+vec2(.047,.009)*time)-.5;
    vec4 swell=texture(waves,xz/43.9+vec2(-.0085,.0056)*time)-.5;
    vec4 breakup=texture(detail,xz*.014+vec2(.006,-.001)*time);
    vec2 slopes=(a.xy*.147+b.zw*.094+c.xz*.061+swell.zy*.079);
    slopes*=max(.119,wind_scale)*mix(.704,1.341,breakup.g)*mix(1.,.46,calm)*(.663+.337*edge)*(1.+wetness*.455);
    slopes+=wave_grad;
    if(wetness>.1 && d<72.){
        slopes+=wetness*(1.-smoothstep(16.,72.,d))*.154*(rings(xz*2.56,TIME*1.39)+rings(xz*2.081+3.15,TIME*1.77));
    }
    vec3 n=normalize(vec3(slopes.x,1.,slopes.y));
    vec3 reflected=reflect(-v,n);
    vec3 flat_ref=vec3(-v.x,v.y,-v.z);
    vec3 vn=mat3(VIEW_MATRIX)*n;
    float angle=clamp(dot(n,v),.002,1.);
    float fr=fresnel_water(angle);
    float rough=.069+.038*wetness;
    vec2 off=vec2(dot(slopes,normalize(vec2(v.z+.00001,-v.x))),dot(slopes,normalize(v.xz+.00001)));
    // Only use a distorted sample if it still lies beyond the surface.
    // The guard keeps the quay and the railings from bleeding into the water.
    vec2 refr_uv=uv+off*vec2(.062,.087)*min(1.,thick*.34)*border(uv,.042);
    float refr_z=eye_depth(refr_uv,INV_PROJECTION_MATRIX);
    float valid=smoothstep(.005,.136,refr_z-zsurf);
    refr_uv=mix(uv,refr_uv,valid);
    float ray_len=min(22.,mix(thick,max(0.,(refr_z-zsurf)*d/max(.001,zsurf)),valid*.91));
    float path=ray_len;
    // Thin sheets over the dark stone retain their slight green absorption.
    if(basin>=4) path+=.148*(1.-smoothstep(.04,.42,submerged));
    vec3 trans=exp(-vec3(1.088,.523,.421)*path*turbidity*basin_optics.w);
    vec3 raw=textureLod(background,refr_uv,0.).rgb;
    // Longer paths through a wind-driven green lake reveal less of the
    // bottom. The screen-space guard above preserves foreground objects.
    vec3 tint=mix(vec3(.014,.045,.046),vec3(.017,.096,.109),smoothstep(.13,.88,breakup.b));
    tint=mix(basin_optics.rgb,tint,basin==0?.49:.201)*mix(.87,1.158,breakup.r);
    float skylight=clamp(sky_power*.584+.036,.038,1.05);
    tint*=skylight;
    float rad=1.-smoothstep(48.,616.,d);
    vec2 mirror_uv=vec2(uv.x,1.-uv.y);
    vec2 shift=off*vec2(-.164,.424)*mix(.48,1.,rad)*mix(.43,1.,edge);
    shift.y+=(world.y-lake_level)*PROJECTION_MATRIX[1][1]/max(1.,d);
    shift*=smoothstep(.014,.233,thick)*border(mirror_uv,.062);
    vec2 puv=mirror_uv+shift;
    vec3 env=sky_at(normalize(mix(flat_ref,reflected,.67)),3.+1.9*(1.-rad))*.877;
    float plane=1.-smoothstep(.012,.052,abs(lake_level-mirror_height));
    float weight=mirror_mix*border(puv,.017)*plane;
    vec3 mirrored=texture(lake_mirror,puv).rgb;
    // A small vertical lobe softens the distant reflection even at rest.
    float scatter=min(1.,wind_scale)*smoothstep(3.,110.,d)*(.216+wind_scale*.67);
    vec2 dy=vec2(.000234,.000688+.00177*abs(a.x)+.0031*scatter);
    mirrored=mirrored*.68+.16*(texture(lake_mirror,puv+dy).rgb+texture(lake_mirror,puv-dy).rgb);
    if(weight<.988 && d<507. && facing<.884 && local_trace>.0 && reflected.y>.002) {
        vec3 direction=normalize(mix(flat_ref,reflected,.72));
        vec4 nearby=shore_trace(VERTEX,mat3(VIEW_MATRIX)*direction,PROJECTION_MATRIX,INV_PROJECTION_MATRIX,d);
        float local_alpha=nearby.a*local_trace*(1.-smoothstep(.51,.884,facing))*(1.-smoothstep(217.,507.,d));
        env=mix(env,nearby.rgb,local_alpha);
    }
    vec3 reflection=mix(env,mirrored*reflect_gain,weight);
    vec3 refracted=mix(tint,raw,trans);
    float capillary_sparkle=max(.0,a.x+b.z*.61);
    float shallow=smoothstep(.02,.342,submerged)*(1.-smoothstep(.411,1.515,submerged));
    float focus1=abs(a.x+b.w+c.z*.56);
    float focus2=abs(a.y-b.z*.7+c.y*.62);
    float caustic=pow(1.-min(1.,min(focus1,focus2)*3.14),4.4)*mix(.31,1.,min(1.,wind_scale*3.));
    refracted+=vec3(.044,.073,.061)*caustic*shallow*(1.-night)*(1.-wetness);
    float sky_blur=clamp(smoothstep(.4,1.74,wind_scale)*smoothstep(5.,92.,d)*.472*(1.-night*.83),.0,.44);
    reflection=mix(reflection,clamp(env,vec3(.0),vec3(1.26))*.771+tint*.071,sky_blur);
    vec3 thin_edge=vec3(.067,.096,.081)*skylight*(1.-smoothstep(.002,.037,submerged))*smoothstep(.0,.012,submerged);
    float glint=max(.0,dot(normalize(v+sun_vec),n));
    sun_disk=pow(glint,1163.)*(1.-wetness)*(.74+capillary_sparkle*1.88);
    sheen=pow(glint,61.)*(1.-.93*wetness);
    fresnel_weight=fr;
    depth_gain=(1.-trans.g);
    NORMAL=vn;
    ROUGHNESS=rough;
    ALBEDO=basin_optics.rgb;
    SPECULAR=0.;
    RADIANCE=vec4(vec3(0.),1.);
    IRRADIANCE=vec4(vec3(0.),1.);
    EMISSION=mix(refracted,reflection,fr)+thin_edge;
    if(debug_pass==1){EMISSION=reflection;}
    if(debug_pass==2){EMISSION=vec3(weight,fr,edge);}
    if(debug_pass==3){EMISSION=vec3(0.);}
    if(debug_pass==4){EMISSION=refracted;}
    ALPHA=smoothstep(-.025,.023,thick);
}
void light(){
    float f=fresnel_weight;
    // Directional sparkle and scatter receive the real cascaded shadows.
    // Nearby path lights add narrow streaks to the reflected image at night.
    float nv=max(dot(NORMAL,LIGHT),.0);
    float highlight=LIGHT_IS_DIRECTIONAL?(sun_disk*5.05+sheen*.153)*sun_shine:pow(max(dot(normalize(VIEW+LIGHT),NORMAL),.0),216.)*.75;
    DIFFUSE_LIGHT+=ATTENUATION*LIGHT_COLOR*(ALBEDO*nv*depth_gain*(1.-f)*.155+vec3(highlight)*(.236+.764*f));
}

