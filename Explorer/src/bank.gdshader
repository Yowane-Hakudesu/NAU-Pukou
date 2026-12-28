shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#include "res://shared.gdshaderinc"
uniform sampler2DArray base_tiles : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray norm_tiles : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D hills : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying float ambient;
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    ambient=UV2.y;
}
void fragment(){
    if(below_mirror(CAMERA_VISIBLE_LAYERS,world.y)){discard;}
    vec3 wn=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
    vec2 coord=world.xz;
    vec4 tone=texture(detail,coord*.00348);
    vec4 small=texture(detail,coord*.0142+vec2(.202,.641));
    float dist=distance(CAMERA_POSITION_WORLD,world);
    vec2 tuv=(coord+vec2(-.32,.32)*world.y)*.216;
    // One continuous projected cover; a separate silt and stone stratum
    // crosses the old material borders independently of the triangle grid.
    vec4 herb=texture(base_tiles,vec3(tuv,13.));
    vec4 cutgrass=texture(base_tiles,vec3(-tuv.yx*.783,12.));
    vec3 land=texture(hills,.5+coord/8192.).rgb;
    vec4 stone=texture(base_tiles,vec3(tuv*1.693,21.));
    vec4 pebble=texture(base_tiles,vec3(tuv*.526,16.));
    vec2 grass_n=texture(norm_tiles,vec3(tuv,13.)).xy-.5;
    vec2 stone_n=texture(norm_tiles,vec3(tuv*1.693,21.)).xy-.5;
    float cover=smoothstep(.226,.754,.71*tone.g+.29*small.b);
    float steep=1.-smoothstep(.48,.88,abs(wn.y));
    vec3 lawn=mix(herb.rgb*vec3(.946,.917,.891),cutgrass.rgb,cover);
    lawn*=mix(vec3(.701,.765,.652),vec3(1.15,1.123,1.019),tone.a);
    lawn*=mix(.813,1.156,small.r);
    float farfield=smoothstep(104.,650.,dist);
    float beyond=smoothstep(4.,25.,UV.y);
    lawn=mix(lawn,land*(.68+.446*tone.r),(.073+.293*beyond)*farfield);
    vec3 rock=mix(stone.rgb,pebble.rgb,.26+.33*small.a)*vec3(.763,.674,.522);
    rock*=.668+.513*small.b;
    float shore=1.-smoothstep(.77,5.69,UV.y);
    float reach=UV.x+(small.g-.5)*.56+(tone.g-.5)*.49;
    float bank=(1.-smoothstep(.097,.567,reach))*shore;
    bank=max(bank,steep*.687*(1.-smoothstep(.74,3.43,reach))*shore);
    float wet=(1.-smoothstep(-.057,.249,reach))*shore;
    vec3 silt=mix(rock*vec3(.862,.955,.701),rock,smoothstep(-.42,.19,UV.x));
    silt*=mix(1.,.585,wet);
    vec3 color=mix(lawn,silt,bank);
    vec2 grad=mix(grass_n,stone_n,bank)*mix(.926,1.16,bank);
    vec3 relief=vec3(grad.x,0.,-grad.y);
    NORMAL=normalize(mat3(VIEW_MATRIX)*(wn+relief-wn*dot(relief,wn)));
    ALBEDO=max(color*.961,vec3(.002))*(1.-.134*wetness);
    AO=clamp(ambient,.24,1.)*mix(.65,1.,mix(herb.a,stone.a,bank));
    ROUGHNESS=mix(.917,.459,wet)-wetness*.096;
    SPECULAR=.241+.159*wet;
}
