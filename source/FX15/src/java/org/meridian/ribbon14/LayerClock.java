package org.meridian.ribbon14;
final class LayerClock {
 static final double[][] CURVES={{0,.028,.10,.69},{0,.03,.77,3.25},{0,.026,1.39,3.4},{.027,.30,1.32,2.55}};
 static final String[] NAMES={"mist","veil","edge","dust"};
 static double s(double v){v=Math.max(0,Math.min(1,v));return v*v*(3-2*v);}
 static float opacity(double time,int layer){double[] k=CURVES[layer];return (float)(s((time-k[0])/(k[1]-k[0]))*(1-s((time-k[2])/(k[3]-k[2]))));}
 static final class Point { final double x,y,z;Point(double x,double y,double z){this.x=x;this.y=y;this.z=z;}
  Point offset(Point d,double k){return new Point(x+d.x*k,y+d.y*k,z+d.z*k);}Point sub(Point d){return new Point(x-d.x,y-d.y,z-d.z);}
  Point cross(Point b){return new Point(y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x);}double len(){return Math.sqrt(x*x+y*y+z*z);}
  Point unit(Point fallback){double l=len();return l<1e-8?fallback:new Point(x/l,y/l,z/l);}
 }
 static final Point Y=new Point(0,1,0),X=new Point(1,0,0);
 private LayerClock(){}
}
