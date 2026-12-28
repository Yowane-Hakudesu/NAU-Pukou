shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#include "res://shared.gdshaderinc"
uniform sampler2DArray base_tiles : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray norm_tiles : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D openings : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D slope : filter_linear_mipmap, repeat_enable;
uniform float diffuse_scale = .91;
// Two fields of diffuse irradiance, each with first directional moment.
// They are generated with visibility-tested rays in the room's local space.
uniform bool use_bounce = false;
uniform sampler3D gi_day: filter_linear, repeat_disable;
uniform sampler3D gi_day_dir: filter_linear, repeat_disable;
uniform sampler3D gi_lamp: filter_linear, repeat_disable;
uniform sampler3D gi_lamp_dir: filter_linear, repeat_disable;
uniform vec3 gi_first;
uniform vec3 gi_step=vec3(1.);
uniform vec3 gi_dims=vec3(1.);
uniform mat4 gi_frame;
uniform vec3 gi_tint=vec3(1.);
uniform vec2 gi_gain=vec2(2.4,4.0);
vec3 bounce_at(vec3 position,vec3 n){
    vec3 s=((position-gi_first)/gi_step+.5+.508*n)/gi_dims;
    vec3 daylight=texture(gi_day,s).rgb;
    vec3 lamplight=texture(gi_lamp,s).rgb;
    vec3 sky_vector=(texture(gi_day_dir,s).rgb*255.-128.)/127.;
    vec3 lamp_vector=(texture(gi_lamp_dir,s).rgb*255.-128.)/127.;
    vec2 a=max(vec2(.107),1.+1.655*vec2(dot(sky_vector,n),dot(lamp_vector,n)));
    return daylight*gi_tint*a.x*gi_gain.x+lamplight*a.y*gi_gain.y;
}
varying float baked;
#include "res://fabric.gdshaderinc"

void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    mid=int(round(UV2.x));
    baked=UV2.y;
    if(world.y>12.78 && world.y<16.32 && abs(world.x-211.)<5.4 && abs((world.x+world.z)*.70710678-297.48)<.56){
        float tag=texelFetch(lookup,ivec2(mid,3),0).w;
        if(tag>2.5 && tag<3.5){
            world+=flag_offset(world,false,TIME);
            VERTEX=(inverse(MODEL_MATRIX)*vec4(world,1.)).xyz;
        }
    }
}

// Mikk-like basis in screen differentials. glTF V points down in the image,
// so an OpenGL tangent-space +Y represents the negative texture derivative.
vec3 brushed(vec3 n,vec3 dp1,vec3 dp2,vec2 du1,vec2 du2,vec2 bump){
    float d=du1.x*du2.y-du1.y*du2.x;
    vec3 t=dp1*du2.y-dp2*du1.y;
    vec3 b=dp1*du2.x-dp2*du1.x;
    t-=n*dot(n,t);b-=n*dot(n,b);
    vec3 extra=(t*inversesqrt(max(1.e-22,dot(t,t)))*bump.x+b*inversesqrt(max(1.e-22,dot(b,b)))*bump.y)*sign(d);
    return normalize(n*sqrt(max(.2,1.-dot(bump,bump)))+extra);
}
void fragment(){
    if(below_mirror(CAMERA_VISIBLE_LAYERS,world.y)){discard;}
    vec4 a=texelFetch(lookup,ivec2(mid,0),0);
    vec4 p=texelFetch(lookup,ivec2(mid,1),0);
    vec4 e=texelFetch(lookup,ivec2(mid,2),0);
    vec4 nt=texelFetch(lookup,ivec2(mid,3),0);
    int category=int(round(p.z));
    vec3 color=a.rgb;
    vec3 n=NORMAL;
    vec3 wn=normalize(mat3(INV_VIEW_MATRIX)*n);
    float flatness=smoothstep(.62,.965,wn.y);
    float rough=p.x;
    float metal=p.y;
    float ao=clamp(baked,.21,1.);
    vec3 glow=e.rgb*mix(e.a,nt.x,night);
    vec2 du1=dFdx(UV),du2=dFdy(UV);
    vec3 dp1=dFdx(VERTEX),dp2=dFdy(VERTEX);
    vec3 shade_coord=world*vec3(.0025,.002,.0025);
    vec4 noise=texture(detail,shade_coord.xz+world.y*.00051);
    float wet=wetness*flatness;
    if (a.a>=-.5){
        vec3 sample_uv=vec3(UV,a.a);
        vec4 diffuse=texture(base_tiles,sample_uv);
        vec4 normal_pack=texture(norm_tiles,sample_uv);
        color=diffuse.rgb;
        ao*=mix(.51,1.,diffuse.a);
        rough=normal_pack.b;
        metal=normal_pack.a;
        vec2 bump=(normal_pack.rg*2.-1.)*nt.y;
        n=brushed(n,dp1,dp2,du1,du2,bump);
        if(category==5){
            vec2 st=UV*vec2(.61,.61);
            vec4 alt=texture(base_tiles,vec3(st.y,-st.x,a.a));
            color=mix(color,alt.rgb,clamp(.47+.37*(noise.b-noise.g),.12,.82));
            color*=mix(vec3(.595,.75,.678),vec3(1.24,1.04,.927),noise.g);
            color*=.81+.37*noise.a;
            rough=max(.695,rough);
            wet*=.136;
        }
    }
    if(nt.w>3.5 && nt.w<4.5){
        float grey=dot(color,vec3(.264,.644,.092));
        color=mix(color,vec3(grey),.38)*vec3(.998,1.071,1.16);
        color*=.885+.16*noise.r+.12*noise.a;
        rough=max(rough,.646);
    }
    if(nt.w>5.5){
        // Ground lamps also light up the raised enamel script and red heart.
        float spill=nt.w>7.5?.239:(nt.w>6.5?.188:.13);
        glow+=color*night*night*spill;
    }
    if(category==1){
        vec3 v=normalize(mat3(INV_VIEW_MATRIX)*VIEW);
        vec3 reflect_dir=reflect(-v,wn);
        float fres=pow(1.-abs(dot(v,wn)),4.);
        vec3 sky=sky_at(reflect_dir,3.55);
        float lightblind=1.;
        if(nt.b>-.5){
            vec3 mask=texture(openings,UV).rgb;
            lightblind=smoothstep(.06,.64,mask.r);
            color*=.37+.55*mask.b+.25*mask.r;
            float occupancy=smoothstep(.25,.55,mask.r+.38*mask.g);
            vec3 light=mix(vec3(1.,.56,.262),vec3(.69,.892,1.),smoothstep(.02,.82,mask.g));
            glow+=light*occupancy*nt.b*(.014+2.54*night*night)*(.20+.80*mask.r);
            glow*=.26+.74*mask.r;
        }
        color*=.65;
        float blend=(.016+.116*fres)*smoothstep(-.19,.14,reflect_dir.y)*mix(.37,1.,ao);
        glow+=sky*blend*mix(.51,1.,lightblind);
        metal*=.67;
        rough=max(rough,.142);
    }
    if(category==7){wet*=.12;}
    // Dark waterlogged stone and intermittent puddles preserve visible
    // pavement aggregate and let fine relief break up reflected highlights.
    if(wet>.01){
        float puddle=smoothstep(.42,.69,.57*noise.a+.17*noise.b+.26*noise.g);
        color*=1.-wet*(.284+.18*puddle);
        rough=mix(rough,.107,wet*(.55+.42*puddle));
        vec2 rip=texture(slope,world.xz*.16+TIME*.011).rg-.5;
        n=normalize(mix(n,NORMAL,wet*puddle*.86)+mat3(VIEW_MATRIX)*vec3(rip.x,0.,rip.y)*.063*wet*puddle);
    }
    ALBEDO=max(vec3(.001),color)*diffuse_scale;
    NORMAL=n;
    METALLIC=clamp(metal,0.,1.);
    ROUGHNESS=clamp(rough,.066,1.);
    SPECULAR=category==5?.25:.46;
    AO=mix(ao,1.,.135);
    AO_LIGHT_AFFECT=.13;
    if(use_bounce){
        vec3 p_room=(gi_frame*vec4(world,1.)).xyz;
        vec3 n_room=normalize(mat3(gi_frame)*wn);
        vec3 bounce=bounce_at(p_room,n_room);
        glow+=min(vec3(.94),bounce)*ALBEDO*(1.-.9*METALLIC)*mix(.24,1.,AO);
    }
    EMISSION=glow;
}

