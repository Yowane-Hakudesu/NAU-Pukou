shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
#include "res://shared.gdshaderinc"
uniform sampler2D front : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D top : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray base_tiles : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform int bark = 15;
uniform sampler2D swapped : filter_nearest, repeat_disable;
varying float hue;
varying flat int variety;
varying float slant;
void vertex() {
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    int mixed_id=int(floor(UV2.x));
    mid=mixed_id%4;
    variety=mixed_id/4;
    hue=fract(UV2.x)*1.13122;
    int index=int(round(UV2.y));
    bool near_branch=index>0 && texelFetch(swapped,ivec2(index%256,index/256),0).r>.05;
    slant=mid==1?smoothstep(.124,.47,normalize(CAMERA_POSITION_WORLD-world).y):1.;
    if(mid<2){
        float w=sin(world.x*.68+world.z*.31+TIME*1.37)+.58*sin(world.x*1.36+TIME*2.1);
        VERTEX.x+=w*(.021+.034*wetness);
        VERTEX.z+=sin(world.x*1.16-TIME*1.741+world.z)*.016;
    }
    if(near_branch || slant<.001){VERTEX=vec3(0.);}
}
void fragment(){
    if(below_mirror(CAMERA_VISIBLE_LAYERS,world.y)){discard;}
    vec4 v;
    if(mid==2){
        vec3 bark_albedo=texture(base_tiles,vec3(UV.x*.46,1.-UV.y*2.27,float(bark))).rgb;
        vec3 bleach=mix(bark_albedo*.765+vec3(.357,.374,.333),bark_albedo,smoothstep(.247,.263,UV.y+.015*hue));
        v=vec4(mix(bark_albedo,bleach,step(1.99,float(variety))*step(float(variety),4.99)),1.);
    }else{
        v=mid==1?texture(top,UV):texture(front,UV);
        // Diffuse leaf volume. Soften the hard normals of the shadow-casting sheets.
        vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL)*(FRONT_FACING?1.:-1.);
        n.y=max(abs(n.y)*.77,.28);
        NORMAL=normalize(mat3(VIEW_MATRIX)*n);
        v.rgb*=mix(vec3(.682,.878,.723),vec3(1.201,1.079,.892),hue);
        v.rgb*=vec3(.591,.719,.666);
        v.a*=slant;
    }
    ALBEDO=v.rgb;
    ROUGHNESS=.87-wetness*.19;
    SPECULAR=.173;
    ALPHA=v.a;
    ALPHA_SCISSOR_THRESHOLD=.312;
    BACKLIGHT=v.rgb*vec3(.115,.168,.081);
}

