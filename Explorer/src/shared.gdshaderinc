// The main and mirror cameras share geometry. Only the reflection camera
// sees the reserved bit. Clip below the corresponding lake instead of
// rendering the lake bed and the reverse side of the terrain into the mirror.
uniform float mirror_height = 0.0;
uniform float wetness : hint_range(0., 1.) = 0.;
uniform float night : hint_range(0., 1.) = 0.;
uniform float indoor = 0.;
uniform vec3 sun_vec = vec3(0.1,0.6,0.8);
uniform vec3 solar = vec3(1.0);
uniform float sky_power = 1.;
uniform float azimuth = 0.;
uniform sampler2D panorama : filter_linear_mipmap, repeat_enable;
uniform sampler2D lookup : filter_nearest, repeat_disable;
uniform sampler2D detail : filter_linear_mipmap, repeat_enable;
varying vec3 world;
varying flat int mid;
vec3 sky_at(vec3 d, float level) {
    vec2 st=vec2(atan(d.z,d.x)/TAU+azimuth,acos(clamp(d.y,-1.,1.))/PI);
    return textureLod(panorama,st,level).rgb*sky_power;
}
float hash21(vec2 v) {
    vec3 a=fract(v.xyx*vec3(.1031,.1030,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
bool below_mirror(uint layers,float h) {
    return (layers&262144u)!=0u && h<mirror_height-.018;
}

