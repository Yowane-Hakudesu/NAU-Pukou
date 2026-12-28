shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
#include "res://shared.gdshaderinc"
uniform sampler2DArray base_tiles : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying float shade;
varying float tint;
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    mid=int(round(UV2.x));
    tint=hash21(MODEL_MATRIX[3].xz);
    shade=UV2.y;
    if(mid>=173 && mid<=210){
        float w=sin(world.x*.77+world.z*.47+TIME*1.47)+.386*sin(world.x*1.136+TIME*2.31);
        float t=clamp(abs(VERTEX.y)*1.42,0.,1.)/max(.62,length(MODEL_MATRIX[0].xyz));
        VERTEX.x+=w*(.018+.025*wetness)*t;
        VERTEX.z+=sin(world.x*1.16+TIME*1.341+world.z)*.013*t;
    }
}
void fragment(){
    if(below_mirror(CAMERA_VISIBLE_LAYERS,world.y)){discard;}
    vec4 a=texelFetch(lookup,ivec2(mid,0),0);
    vec3 c=a.rgb;
    bool leaf=mid>=173&&mid<=210;
    if(a.a>-.5)c=texture(base_tiles,vec3(UV,a.a)).rgb;
    if(leaf){
        vec3 n=mat3(INV_VIEW_MATRIX)*NORMAL;
        n.y=abs(n.y)*.686+.287;
        NORMAL=normalize(mat3(VIEW_MATRIX)*n);
        c*=mix(vec3(.462,.626,.611),vec3(.874,.856,.748),tint);
        c*=.446+.703*shade;
        float vein=1.-smoothstep(.0,.043,abs(UV.x-.5));
        c*=.953+.125*vein+.178*(.5-UV.y);
        BACKLIGHT=c*.382;
    }else if(mid==331){
        vec3 fibre=texture(base_tiles,vec3(world.xz*1.3+vec2(world.y*.16,world.y*.32),15.)).rgb;
        c=vec3(.374,.361,.318)+fibre*.84;
    }
    ALBEDO=c*(1.-.164*wetness);
    ROUGHNESS=(leaf?.754:.871)-wetness*.188;
    SPECULAR=leaf?.157:.274;
    AO=shade;
    AO_LIGHT_AFFECT=.288;
}

