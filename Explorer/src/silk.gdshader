shader_type spatial;
render_mode cull_back, shadows_disabled, diffuse_burley, specular_schlick_ggx;
#include "res://shared.gdshaderinc"
uniform sampler2D red : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D blue : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
#include "res://fabric.gdshaderinc"
varying float soft;
void vertex(){
    vec3 q=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    mid=int(round(UV2.x));
    float data=texelFetch(lookup,ivec2(mid,3),0).w;
    q+=flag_offset(q,data>1.5,TIME);
    VERTEX=(inverse(MODEL_MATRIX)*vec4(q,1.)).xyz;
    world=q;
    soft=UV2.y;
}
void fragment(){
    if(below_mirror(CAMERA_VISIBLE_LAYERS,world.y)){discard;}
    float ink=texelFetch(lookup,ivec2(mid,3),0).w;
    vec3 white=vec3(1.);
    vec3 c=ink>.5?texture(red,UV).rgb:(ink<-.5?texture(blue,UV).rgb:white);
    if(ink>1.5)c=texelFetch(lookup,ivec2(mid,0),0).rgb*1.184;
    float grain=texture(detail,world.xy*.031+world.z*.011).r;
    ALBEDO=c*(.754+.075*grain);
    AO=clamp(soft,.76,1.);
    ROUGHNESS=.81;
    SPECULAR=.19;
    BACKLIGHT=.238*ALBEDO;
    EMISSION=night*.125*ALBEDO;
}
