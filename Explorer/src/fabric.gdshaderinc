// Apply the same displacement to the free hem, stars and both print layers.
// q is in metres. This is a 45 degree local frame, offset from campus ENU.
uniform float wave_force=1.;
vec3 flag_offset(vec3 q,bool central,float now){
    float x=(q.x-q.z)*.70710678-3.25;
    float side=central ? 0. : sign(x);
    float u=clamp((side*3.34-x)/(central?3.11:2.62),0.,1.);
    float phase=now*3.1-u*8.7+q.y*.63+side*1.17;
    float bend=.098*wave_force*u*(.546+.454*u);
    float sway=-.70710678*bend*(sin(phase)+.26*sin(phase*1.641));
    return vec3(sway,.308*bend*cos(phase),sway);
}

