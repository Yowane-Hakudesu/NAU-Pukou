shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;
#include "res://shared.gdshaderinc"
uniform sampler2DArray species : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2DArray base_tiles : source_color, filter_linear_mipmap, repeat_enable;
varying float shade;
varying float tint;
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    mid=int(round(UV2.x));
    shade=UV2.y;
    tint=hash21(MODEL_MATRIX[3].xz);
    bool moving=(mid>=408||mid==400||mid==401||mid==403||mid==406|| (mid>=173&&mid<=210));
    if (moving) {
        float breeze=(.008+.014*wetness)*(sin(world.z*.816+world.x*.271+TIME*1.43)+sin(world.z*1.7+TIME*2.193)*.37);
        float soft=clamp(VERTEX.y*.96,.073,1.18);
        float sway=breeze*soft/max(.83,length(MODEL_MATRIX[0].xyz));
        VERTEX.x+=sway*1.147;
        VERTEX.z+=sway*.584;
    }
}
void fragment(){
    if(below_mirror(CAMERA_VISIBLE_LAYERS,world.y)){discard;}
    bool blade=mid>=408||mid==400||mid==401||mid==403||mid==406||(mid>=173&&mid<=210);
    vec4 p;
    if(mid>=400){
        p=texture(species,vec3(UV,float(min(8,mid-400))));
        if(mid>=408){
            vec3 tone=mid==409?vec3(.314,.476,.252):(mid==410?vec3(.193,.292,.165):vec3(.265,.402,.228));
            p.rgb*=tone;
        }else if(blade){
            p.rgb*=vec3(.731,.883,.744);
        }
    }else{
        vec4 a=texelFetch(lookup,ivec2(mid,0),0);
        p=vec4(a.rgb,1.);
        if(a.a>-.5)p.rgb=texture(base_tiles,vec3(UV,a.a)).rgb;
    }
    if(mid==331)p.rgb=vec3(.424,.418,.387)*mix(.884,1.106,tint);
    if(blade){
        vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL)*(FRONT_FACING?1.:-1.);
        n.y=.286+abs(n.y)*.642;
        NORMAL=normalize(mat3(VIEW_MATRIX)*n);
        p.rgb*=mix(vec3(.774,.876,.875),vec3(1.107,1.045,.79),tint);
        p.rgb*=.423+.684*shade;
        BACKLIGHT=p.rgb*.371;
    }
    ALBEDO=p.rgb*(1.-.155*wetness);
    ALPHA=p.a;
    ALPHA_SCISSOR_THRESHOLD=mid>=408?.208:.331;
    ROUGHNESS=(blade?.769:.84)-wetness*.148;
    SPECULAR=blade?.158:.26;
    AO=shade;
    AO_LIGHT_AFFECT=.394;
}

