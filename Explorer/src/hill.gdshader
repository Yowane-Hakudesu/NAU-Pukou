shader_type spatial;
render_mode cull_disabled;
#include "res://shared.gdshaderinc"
uniform sampler2D hills : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
    if(below_mirror(CAMERA_VISIBLE_LAYERS,world.y)){discard;}
    vec2 w=world.xz*.0025;
    vec4 a=texture(detail,w);
    vec3 img=texture(hills,UV).rgb;
    ALBEDO=img*(.725+.29*a.b+.125*a.a);
    AO=clamp(UV2.y,.24,1.);
    ROUGHNESS=.89;
    SPECULAR=.193;
}

