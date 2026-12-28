shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#include "res://shared.gdshaderinc"
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    mid=int(round(UV2.x));
}
void fragment(){
    if(below_mirror(CAMERA_VISIBLE_LAYERS,world.y)){discard;}
    vec4 al=texelFetch(lookup,ivec2(mid,0),0);
    vec4 p=texelFetch(lookup,ivec2(mid,1),0);
    float f=pow(1.-abs(dot(VIEW,NORMAL)),4.);
    ALBEDO=al.rgb*.37;
    ROUGHNESS=p.w>.45?.43:.115;
    METALLIC=.28;
    ALPHA=mix(p.w,.715,f);
    SPECULAR=.651;
}

