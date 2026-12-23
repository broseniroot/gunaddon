"""Original exterior-only voxel art for Kordon Precision. All coordinates are arbitrary game art units."""
from meshkit import *
from math import cos,sin,pi,sqrt
S=.62
class Design:
    def __init__(self,name,scope=False):
        self.name=name;self.scope=scope;self.b={};self.parts=[];self.labels={};self.meta={}
    def pt(self,x,h,s):return np.array([S*x,(0 if self.scope else 7.10)+S*h,(0 if self.scope else 24)-S*s])
    def bone(self,k,p=None,point=(0,0,0),raw=False,rot=None):
        a=point if raw else self.pt(*point);self.b[k]={'name':k,'pivot':clamp(a)}
        if p:self.b[k]['parent']=p
        if rot:self.b[k]['rotation']=rot
        return k
    def cube(self,k,lab,p,siz,mat,rot=None,priority=False,only=None):
        p=np.array(p,float);siz=np.array(siz,float); c={'origin':clamp(p-siz/2),'size':clamp(siz)};idx=len(self.b[k].setdefault('cubes',[]))
        if rot is not None and np.max(np.abs(rot))>.0001:c['pivot']=clamp(p);c['rotation']=clamp(rot)
        self.b[k]['cubes'].append(c); self.labels[(k,idx)]=lab
        self.parts.append((k,lab,c,mat,priority,only));return c
    def box(self,k,lab,s1,s2,h1,h2,w,mat,x=0,rot=None,priority=False,only=None):return self.cube(k,lab,self.pt(x,(h1+h2)/2,(s1+s2)/2),S*np.array([w,h2-h1,s2-s1]),mat,rot,priority,only)
    def rod(self,k,lab,s1,h1,s2,h2,w,t,mat,x1=0,x2=None):
        if x2 is None:x2=x1
        a=self.pt(x1,h1,s1);b=self.pt(x2,h2,s2);d=b-a;ll=np.linalg.norm(d);zz=d/ll
        up0=np.array([0,1.,0])
        if abs(zz@up0)>.98:up0=np.array([0.,0,1.])
        xx=np.cross(up0,zz);xx/=np.linalg.norm(xx);yy=np.cross(zz,xx)
        return self.cube(k,lab,(a+b)/2,[w*S,t*S,ll],mat,to_euler(np.stack([xx,yy,zz],axis=1)))
    def tube(self,k,lab,s1,s2,h,r1,r2,mat,n=8,th=.35,x=0):
        # Tapered external facades are closed at ends only where other art calls cap().
        for i in range(n):
            t=2*pi*(i+.5)/n;rad=np.array([sin(t),cos(t),0.]);tng=np.array([cos(t),-sin(t),0.])
            a=self.pt(x,h,s1)+S*(r1-th/2)*rad;b=self.pt(x,h,s2)+S*(r2-th/2)*rad
            zz=(a-b);ll=np.linalg.norm(zz);zz/=ll; yy=np.cross(zz,tng);yy/=np.linalg.norm(yy)
            sg=np.stack([tng,yy,zz],axis=1);tw=2*max(r1,r2)*math.tan(pi/n)+.04
            self.cube(k,lab+' facet %02d'%(i+1),(a+b)/2,S*np.array([tw,th,ll/S+.035]),mat,to_euler(sg))
    def cap(self,k,lab,s,h,r,mat,x=0,depth=.14,n=8): 
        # fill disk without oversized square corners
        steps=max(3,n//2);div=2*r/steps
        for i in range(steps):
            v=-r+(i+.5)*div; half=sqrt(max(.01,r*r-v*v));self.box(k,lab,s-depth/2,s+depth/2,h+v-div/2,h+v+div/2,2*half,mat,x=x)
    def pinX(self,k,lab,x,s,h,r,mat):
        self.cube(k,lab,self.pt(x,h,s),S*np.array([.10,1.4*r,2*r]),mat,[40,0,0],priority=False)
    def geom(self):
        return {'format_version':'1.12.0','minecraft:geometry':[{'description':{'identifier':'geometry.kordon_precision.'+self.name,'texture_width':512,'texture_height':512,'visible_bounds_width':8,'visible_bounds_height':4,'visible_bounds_offset':[0,1,0]},'bones':list(self.b.values())}]}
def to_euler(R):
    y=np.arcsin(np.clip(-R[2,0],-1,1))
    if abs(np.cos(y))<1e-7:x=0;z=np.arctan2(-R[0,1],R[1,1])
    else:x=np.arctan2(R[2,1],R[2,2]);z=np.arctan2(R[1,0],R[0,0])
    return np.rad2deg([x,y,z])
