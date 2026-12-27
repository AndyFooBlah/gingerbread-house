"""Build the relief height maps (textures/*_h.png) from the photo textures.
White icing becomes a rounded bead, each candy a dome. Run: python3 tools/heightmaps.py (needs opencv-python, numpy)."""
import cv2,numpy as np,sys,os
HMAX=.08          # model units represented by 255 in the height map
PXU=1024           # texture pixels per model unit (roofs); sides use 1000
def heightmap(path,pxu,out,scale=.5,show=None,extra=(),flat=()):
    im=cv2.imread(path);h,w=im.shape[:2];roof=os.path.exists(path.replace('.jpg','_candy_mask.png'))
    hsv=cv2.cvtColor(cv2.GaussianBlur(im,(5,5),0),cv2.COLOR_BGR2HSV).astype(int)
    H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
    icing=((V>178)&(S<62)).astype(np.uint8)
    red=((H<8)|(H>168))&(S>120)&(V>70)
    green=(H>38)&(H<95)&(S>80)&(V>45)
    orange=(H>=8)&(H<26)&(S>175)&(V>150)
    other=(S>150)&(V>200)&~((H>=8)&(H<30))   # yellows, pinks, blues
    blue=(H>85)&(H<120)&(S>60)&(V>120)
    candy=(red|green|orange|other|blue).astype(np.uint8)
    k=np.ones((3,3),np.uint8)
    icing=cv2.morphologyEx(icing,cv2.MORPH_OPEN,k);candy=cv2.morphologyEx(candy,cv2.MORPH_OPEN,k)
    # icing: rounded bead, capped thickness
    d=cv2.distanceTransform(icing,cv2.DIST_L2,5)/pxu
    cap=.026                                  # the border bead is thick; thin piping comes out lower
    hi=np.where(icing>0,cap*np.sqrt(np.clip(d/(cap*.8),0,1)),0)
    # candies: each blob gets a cap-shaped dome; big blobs (gumdrops, logs, peppermints) stand tall
    hc=np.zeros((h,w),np.float32)
    n,lab,st,_=cv2.connectedComponentsWithStats(candy,8)
    dc=cv2.distanceTransform(candy,cv2.DIST_L2,5)/pxu
    for i in range(1,n):
        a=st[i,cv2.CC_STAT_AREA]
        if a<25:continue
        m=lab==i;dm=dc[m].max()
        if a>2500 and not roof:               # gumdrops and big candies on the walls: domes
            hmax=min(.05,1.15*dm);t=np.clip(dc[m]/dm,0,1);hc[m]=hmax*np.sqrt(1-(1-t)**2);continue
        # sprinkles (holly, trees, canes, dots) are flat chunky pieces: a mesa with steep sides
        hmax=.012 if a<2500 else .013
        t=np.clip(dc[m]/.004,0,1);hc[m]=hmax*t*t*(3-2*t)
    cm=path.replace('.jpg','_candy_mask.png')
    if os.path.exists(cm): hc[cv2.imread(cm,0)>0]=0   # flat bed under the 3D candies
    # sprinkles sit on top of the icing around them, not sunk into it
    # (the icing is measured as one body with the sprinkles pressed into it, so a dot on the thick
    #  border bead rides on the full bead instead of sitting in a hole)
    body=((icing>0)|(hc>0)).astype(np.uint8)
    d2=cv2.distanceTransform(body,cv2.DIST_L2,5)/pxu
    bed=np.where(body>0,cap*np.sqrt(np.clip(d2/(cap*.8),0,1)),0)
    ht=np.where(hc>0,bed+hc,np.where(icing>0,np.maximum(hi,bed),0))
    for (cx,cy,r,hm) in extra:   # candies the colour masks split up, such as the striped peppermint
        yy,xx=np.mgrid[0:h,0:w];t=np.clip(1-np.hypot(xx-cx,yy-cy)/r,0,1)
        ht=np.maximum(ht,hm*np.sqrt(1-(1-t)**2))
    for (x0,y0,x1,y1) in flat:   # pieces modelled as solid meshes in the page (the door awning): no relief there
        ht[y0:y1,x0:x1]=0
    ht=cv2.GaussianBlur(ht.astype(np.float32),(0,0),1.0)
    small=cv2.resize(ht,(int(w*scale),int(h*scale)),interpolation=cv2.INTER_AREA)
    cv2.imwrite(out,np.clip(small/HMAX*255,0,255).astype(np.uint8))
    if show:
        v=im.copy();v[icing>0]=(255,0,255);v[candy>0]=(0,255,255);cv2.imwrite(show,cv2.resize(v,None,fx=.45,fy=.45))
    print(out,small.shape,'max',ht.max().round(4))
import os
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','textures')+os.sep
FLAT={'front':[(228,668,752,872),(345,592,458,728)]}   # awning tubes and the gumdrop above them
for f,p,ex in [('front',1024,()),('back',1024,()),('roof_left',1024,()),('roof_right',1024,()),('side_left',1000,()),('side_right',1000,())]:
    heightmap(T+f+'.jpg',p,T+f+'_h.png',extra=ex,flat=FLAT.get(f,()))
