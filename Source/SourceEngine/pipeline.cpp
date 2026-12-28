// Small geometry helpers for the NAU Pukou Source build. No Source SDK required.
// cl /nologo /LD /EHsc /O2 /fp:precise /std:c++17 pipeline.cpp
#include <math.h>
#include <stdio.h>
#include <stdint.h>
inline int min(int a,int b){return a<b?a:b;}
inline int max(int a,int b){return a>b?a:b;}
inline float min(float a,float b){return a<b?a:b;}
inline float max(float a,float b){return a>b?a:b;}
#ifdef _WIN32
#define EX extern "C" __declspec(dllexport)
#else
#define EX extern "C"
#endif
struct Vec {float x,y,z;};
inline float sq(float x){return x*x;}
EX void zmap(int n, const Vec *T,const uint16_t *K,int w,int h,float *z,uint16_t *m,float xlo, float yhi,float scale,float dx,float dy){
 // pixel centres at half-integer raster positions
 for(int i=0;i<n;i++,T+=3){
  float x[3],y[3];
  for(int j=0;j<3;j++){
   x[j]=(T[j].x-dx*T[j].z-xlo)*scale-.5f;
   y[j]=(yhi-T[j].y+dy*T[j].z)*scale-.5f;
  }
  int a0=max(0,(int)ceil(min(x[0],min(x[1],x[2]))-.0001f));
  int b0=max(0,(int)ceil(min(y[0],min(y[1],y[2]))-.0001f));
  int a1=min(w-1,(int)floor(max(x[0],max(x[1],x[2]))+.0001f));
  int b1=min(h-1,(int)floor(max(y[0],max(y[1],y[2]))+.0001f));
  if(a0>a1||b0>b1)continue;
  float a=x[1]-x[0],b=y[1]-y[0],c=x[2]-x[0],d=y[2]-y[0];
  float g=T[1].z-T[0].z,j=T[2].z-T[0].z;
  float den=a*d-b*c;
  if(fabsf(den)<1.e-9f)continue;
  float inv=1.f/den;
  for(int v=b0;v<=b1;v++){
   float py=v-y[0];
   for(int u=a0;u<=a1;u++){
    float px=u-x[0];
    float l=(px*d-py*c)*inv;
    if(l<-.00001f||l>1.00001f)continue;
    float r=(py*a-px*b)*inv;
    if(r<-.00001f||l+r>1.00001f)continue;
    int index=v*w+u;
    float Z=T[0].z+g*l+j*r;
    if(Z>=z[index]-.001f){
     z[index]=Z;
     if(m)m[index]=K[i];
    }
   }
  }
 }
}
inline unsigned char clamp8(float x){return (unsigned char)(max(0.f,min(x,255.f))+.5f);}
inline float mixf(float a,float b,float f){return a+(b-a)*f;}
EX void groundtex(int w,int h,const float* z,const uint16_t *m,const unsigned char*tx,int resolution,const float* rep,unsigned char *out,float xlo,float yhi,float scale,const uint8_t*ao,const uint8_t*variation){
 for(int i=0;i<h;i++){
  float y=yhi-(i+.5f)/scale;
  for(int j=0;j<w;j++,out+=3){
   float x=xlo+(j+.5f)/scale;
   int idx=i*w+j;
   int id=m[idx];
   float s=rep[id];
   float u=(x+1152)*s,v=(1152-y)*s;
   int U=(int)floor(u),V=(int)floor(v);
   float fu=u-U,fv=v-V;
   U&=(resolution-1); V&=(resolution-1);
   int U2=(U+1)&(resolution-1),V2=(V+1)&(resolution-1);
   const unsigned char* base=tx+id*resolution*resolution*3;
   float k=(float)ao[idx]/255.f;
   float d=(variation[idx]-128.f)/400.f;
   for(int c=0;c<3;c++){
    float p=mixf(base[(V*resolution+U)*3+c],base[(V*resolution+U2)*3+c],fu);
    float q=mixf(base[(V2*resolution+U)*3+c],base[(V2*resolution+U2)*3+c],fu);
    out[c]=clamp8(mixf(p,q,fv)*(k+d));
   }
  }
 }
}
EX void shades(const float*Z,int w,int h,float xlo,float yhi,float scale,const float* depths,int dim,float x0,float y0,float ds,float dx,float dy,unsigned char *out){
 for(int i=0;i<h;i++){
  float y=yhi-(i+.5f)/scale;
  for(int j=0;j<w;j++){
   float x=xlo+(j+.5f)/scale;
   float z=Z[i*w+j];
   float u=((x-z*dx)-x0)*ds-.5f,v=(y0-(y-z*dy))*ds-.5f;
   int U=int(floor(u)),V=int(floor(v));
   if(U<0||U>=dim-1||V<0||V>=dim-1){
    out[i*w+j]=255;continue;
   }
   float a[4];
   for(int k=0;k<4;k++){
    float test=depths[(V+k/2)*dim+U+k%2]-z;
    a[k]=min(1.f,max(0.f,(test-.19f)*2.8f));
   }
   out[i*w+j]=clamp8(255.f-82.f*mixf(mixf(a[0],a[1],u-U),mixf(a[2],a[3],u-U),v-V));
  }
 }
}
EX int smd(const char *file,int n,const float* xyz,const float* normals,const float* uv,const int *id,const char **mats){
 FILE *f=fopen(file,"wb"); if(!f)return 0;
 setvbuf(f,nullptr,_IOFBF,262144);
 fputs("version 1\nnodes\n0 \"root\" -1\nend\nskeleton\ntime 0\n0 0 0 0 0 0 0\nend\ntriangles\n",f);
 for(int i=0;i<n;i++,xyz+=9,normals+=9,uv+=6){
  fprintf(f,"%s\n",mats[id[i]]);
  // StudioMDL rotates source Z-up vectors by +90 degrees and uses CW faces.
  for(int j=2;j>=0;j--){
   const float*p=xyz+3*j,*k=normals+3*j,*t=uv+2*j;
   fprintf(f,"0 %.5f %.5f %.5f %.6f %.6f %.6f %.6f %.6f\n",p[1],-p[0],p[2],k[1],-k[0],k[2],t[0],t[1]);
  }
 }
 fputs("end\n",f);return fclose(f)==0;
}

