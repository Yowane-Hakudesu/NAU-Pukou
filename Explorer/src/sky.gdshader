shader_type sky;
uniform sampler2D panorama : filter_linear_mipmap, repeat_enable;
uniform float azimuth = 0.0;
uniform float sky_power = 1.0;
uniform vec3 sun_vec=vec3(0.,.62,.78);
uniform vec3 solar=vec3(1.);
uniform float night = 0.0;
uniform float wetness = 0.0;
void sky() {
    vec2 coords = vec2(atan(EYEDIR.z,EYEDIR.x)/TAU+azimuth,acos(clamp(EYEDIR.y,-1.,1.))/PI);
    vec3 sky=textureLod(panorama,coords,AT_CUBEMAP_PASS?2.1:0.0).rgb*sky_power;
    if(!AT_CUBEMAP_PASS){
        float ang=length(EYEDIR-sun_vec);
        sky+=solar*(1.0-wetness)*mix(1.,6.,night)*(21.*(1.-smoothstep(.00449,.00536,ang))+.225*exp(-124.*ang));
    }
    COLOR=sky;
}

