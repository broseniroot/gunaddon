"""Orthographic face-and-UV renderer with two actual-geometry shadow passes; offscreen proof of delivered Bedrock models."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
from meshkit import *
def norm(n):
    n=np.array(n,float); return n/(np.linalg.norm(n) or 1)
def basis(v,up0=(0,1,0)):
    v=norm(v); r=np.cross(up0,v)
    if np.linalg.norm(r)<0.005:r=np.array([0,0,-1])
    r=norm(r);return r,norm(np.cross(v,r)),v
def proj(w,cam): 
    r,u,v,t,s,wid,hei=cam
    return np.stack(((w-t)@r*s+wid/2, hei/2-(w-t)@u*s,(w-t)@v),axis=-1)
def fit(vertices,v,size,margin=.9,center=None,span=None):
    r,u,v=basis(v); q=vertices.reshape(-1,3); a,b=q@r,q@u;lo=np.array([min(a),min(b)]);hi=np.array([max(a),max(b)]);m=(hi+lo)/2
    t=m[0]*r+m[1]*u+(q@v).mean()*v if center is None else np.array(center,float)
    s=(size[0]/span if span else margin*min(size[0]/max(hi[0]-lo[0],.01),size[1]/max(hi[1]-lo[1],.01)))
    return (r,u,v,t,s,*size)
def pixels(quad,W,H):
    a,b,c,d=quad; dx=b-a; dy=d-a;det=dx[0]*dy[1]-dx[1]*dy[0]
    if abs(det)<.01:return
    x0=max(0,math.floor(quad[:,0].min()));x1=min(W,math.ceil(quad[:,0].max()));y0=max(0,math.floor(quad[:,1].min()));y1=min(H,math.ceil(quad[:,1].max()))
    if x0>=x1 or y0>=y1:return
    yy,xx=np.ogrid[y0:y1,x0:x1];xx=xx+.5-a[0];yy=yy+.5-a[1];uu=(xx*dy[1]-yy*dy[0])/det;vv=(yy*dx[0]-xx*dx[1])/det
    return (slice(y0,y1),slice(x0,x1)),uu,vv,(uu>=0)&(uu<=1)&(vv>=0)&(vv<=1),a[2]+dx[2]*uu+dy[2]*vv
def shadowmap(faces,verts,light):
    W,H=800,500;cam=fit(verts,light,(W,H),.93); depth=np.full((H,W),-1e5)
    for w,n,uv,tx,k in faces:
        if n@cam[2]<.002:continue
        p=pixels(proj(w,cam),W,H)
        if not p:continue
        reg,uu,vv,mask,z=p
        x,y=uv['uv'];sx,sy=uv['uv_size'];tw,th=tx.shape[1],tx.shape[0]
        alpha=tx[np.clip((y+sy*vv).astype(int),0,th-1),np.clip((x+sx*uu).astype(int),0,tw-1),3]
        d=depth[reg]; np.maximum(d,np.where(mask&(alpha>127),z,-1e5),out=d)
    return cam,depth
def render(faces,view,size=(1200,565),margin=.9,center=None,span=None,ss=1,shadow=True):
    W,H=size[0]*ss,size[1]*ss
    faces=list(faces); v=norm(view); verts=np.stack([a[0] for a in faces]);cam=fit(verts,view,(W,H),margin,center,span)
    deep=np.full((H,W),-1.e5); rgba=np.zeros((H,W,4),dtype=np.uint8)
    key=norm((.60,.96,.30)); fill=norm((-.65,.43,-.64)); rim=norm((.18,.38,-.91))
    sh=shadowmap(faces,verts,key) if shadow else None
    for w,n,uv,tx,k in faces:
        ndv=n@v
        if ndv < .003:continue
        p=pixels(proj(w,cam),W,H)
        if p is None:continue
        reg,uu,vv,mask,z=p;depth=deep[reg];active=mask&(z>depth+.000001)
        if not np.any(active):continue
        iy,ix=np.nonzero(active);U,V=uu[iy,ix],vv[iy,ix]
        a,b=uv['uv'];su,sv=uv['uv_size'];tex=tx[np.clip((b+sv*V).astype(int),0,tx.shape[0]-1),np.clip((a+su*U).astype(int),0,tx.shape[1]-1)]
        vis=tex[:,3]>80
        if not vis.any():continue
        spec=max(0,n@norm(key+v))**20
        illum=max(0,n@key); ambient=.68+.16*(n[1]+1)/2; oc=np.ones(len(U))
        if sh and illum:
            wc=w[0]+U[:,None]*(w[1]-w[0])+V[:,None]*(w[3]-w[0]); shcam,sz=sh; co=proj(wc,shcam); sc,sr=np.clip(co[:,0].astype(int),0,sz.shape[1]-1),np.clip(co[:,1].astype(int),0,sz.shape[0]-1)
            bias=.15+.09/(.2+illum)
            oc=np.where(co[:,2]+bias<sz[sr,sc],.18,1.)
        base=tex[:,:3].astype(float); lum=tex[:,:3].mean(axis=1)
        # Dark metal catches softboxes even when base atlas values are near black
        light=ambient+.40*illum*oc+.19*max(0,n@fill); c=base*light[:,None]
        hi=spec*11*oc; c+=np.stack([hi*1.03,hi*1.02,hi],axis=1)
        rimshine=(max(0,n@norm(rim+v))**25)*(2.8+4*(1-ndv)); c+=rimshine*np.array([.70,.92,1.1])
        c=np.clip(c,0,255).astype(np.uint8)
        iy,ix=iy[vis],ix[vis];depth[iy,ix]=z[iy,ix]; dest=rgba[reg];dest[iy,ix,:3]=c[vis];dest[iy,ix,3]=255
    im=Image.fromarray(rgba)
    if ss>1:im=im.resize(size,Image.Resampling.LANCZOS)
    return im
