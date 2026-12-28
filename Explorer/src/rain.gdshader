shader_type spatial;
render_mode cull_disabled, unshaded, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D roof : filter_nearest, repeat_disable;
uniform float amount=0.;
uniform float time_of_day=0.;
uniform float normalized_wind=1.;
varying float drop_gain;
float random_from(float index) { return fract(sin(mod(index,65535.)*.6181342+3.79)*16735.625); }
void vertex(){
    float k=float(INSTANCE_ID);
    vec3 a=vec3(random_from(k+.61),random_from(k+506.8),random_from(k+9434.55));
    float v=random_from(k+683.34);
    float rate=mix(5.1,9.35,v);
    float t=mod(TIME,3600.);
    vec3 down=normalize(vec3(.146*normalized_wind,-1.,.045*normalized_wind));
    vec3 region=vec3(23.,13.,23.);
    vec3 p=region*(a-.5)+t*down*rate;
    vec3 cam=CAMERA_POSITION_WORLD;
    p=mod(p-cam+region*.5,region)-region*.5+cam;
    vec2 grid=(floor(p.xz+.5)+1024.5)/2049.;
    vec2 terrain=textureLod(roof,grid,0.).rg;
    float y=dot(terrain,vec2(255.,65280.))*.01-32.;
    float d=distance(cam,p);
    float len=.046+v*.17;
    float cover=smoothstep(.0,.17,p.y-y);
    float blend=smoothstep(.486,1.65,d)*(1.-smoothstep(7.66,10.73,d))*cover;
    float w=.0014+d*.00071;
    vec3 lateral=normalize(cross(normalize(cam-p),down));
    float tip=UV.y-.5;
    vec3 world=p+down*tip*len+lateral*(UV.x-.5)*w;
    drop_gain=amount*blend*(.077+.178*v);
    if (blend<.001)world=vec3(.0);
    VERTEX=(inverse(MODEL_MATRIX)*vec4(world,1.)).xyz;
}
void fragment(){
    vec2 f=abs(UV-.5)*2.;
    float a=drop_gain*(1.-smoothstep(.08,1.,f.x))*(1.-smoothstep(.18,1.,f.y))*(.797+.203*UV.y);
    ALBEDO=mix(vec3(.646,.702,.75),vec3(.148,.19,.229),time_of_day);
    ALPHA=a;
}

