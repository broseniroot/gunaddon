package dev.kordon.precision;
/** This is an audio trigger for the camera, not collision or trajectory evaluation. Values are Minecraft blocks. */
final class PassSound {
 static boolean near(double ax,double ay,double az,double bx,double by,double bz,double px,double py,double pz){
    double dx=bx-ax,dy=by-ay,dz=bz-az,len=dx*dx+dy*dy+dz*dz;if(len<.09)return false;
    double f=((px-ax)*dx+(py-ay)*dy+(pz-az)*dz)/len;
    if(f<0 || f>1)return false;double xx=px-ax-f*dx,yy=py-ay-f*dy,zz=pz-az-f*dz;
    return xx*xx+yy*yy+zz*zz<=4.84;
 }
}
