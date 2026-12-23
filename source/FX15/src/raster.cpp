// Real mesh studio renderer. Depth and perspective-correct UVs; known game geometry only.
#include <cstdint>
#include <cmath>
#include <algorithm>
extern "C" void draw(int w,int h,int n,const float* pts,const float* uvs,const float* light,const int* texid,const uint8_t* tex,int tw,int th,uint8_t* out,float* depth) {
 for(int q=0;q<n;q++) for(int j=0;j<2;j++){
  int k[3]={q*4,q*4+j+1,q*4+j+2}; const float *a=pts+k[0]*3,*b=pts+k[1]*3,*c=pts+k[2]*3; if(std::min({a[2],b[2],c[2]})<=0)continue;
  float ax=b[0]-a[0],ay=b[1]-a[1],bx=c[0]-a[0],by=c[1]-a[1],det=ax*by-bx*ay;if(std::fabs(det)<1e-6f)continue;
  int x0=std::max(0,(int)std::floor(std::min({a[0],b[0],c[0]}))), x1=std::min(w-1,(int)std::ceil(std::max({a[0],b[0],c[0]})));
  int y0=std::max(0,(int)std::floor(std::min({a[1],b[1],c[1]}))), y1=std::min(h-1,(int)std::ceil(std::max({a[1],b[1],c[1]})));
  float den=1/det;for(int y=y0;y<=y1;y++){float dy=y+.5f-a[1];for(int x=x0;x<=x1;x++){
   float dx=x+.5f-a[0],s=(dx*by-dy*bx)*den,t=(ax*dy-ay*dx)*den,l=1-s-t;if(s<0||t<0||l<0)continue;
   float z=l*a[2]+s*b[2]+t*c[2];int i=y*w+x;if(z<=depth[i])continue;
   float la=l*a[2]/z,lb=s*b[2]/z,lc=t*c[2]/z;float u=la*uvs[2*k[0]]+lb*uvs[2*k[1]]+lc*uvs[2*k[2]],v=la*uvs[2*k[0]+1]+lb*uvs[2*k[1]+1]+lc*uvs[2*k[2]+1];
   int ix=std::clamp(int(u*tw),0,tw-1),iy=std::clamp(int((1-v)*th),0,th-1);
   const uint8_t*sample=tex+4*((texid[q]*th+iy)*tw+ix);if(sample[3]<100)continue;
   depth[i]=z;for(int k=0;k<3;k++){float col=(sample[k]*light[q*4+k]+light[q*4+3]);out[i*4+k]=std::clamp(int(col+.5f),0,255);}out[4*i+3]=255;
  }}
 }
}
