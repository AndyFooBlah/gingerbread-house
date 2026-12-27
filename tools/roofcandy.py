"""Find the real candies on each roof photo, export them as 3D candy specs, and a mask of
where they sit so the height map leaves a flat bed under them."""
import cv2,numpy as np,json,os
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','textures')+os.sep
PX=1024
def masks(im):
    hsv=cv2.cvtColor(cv2.GaussianBlur(im,(5,5),0),cv2.COLOR_BGR2HSV).astype(int);H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
    icing=((V>178)&(S<62)).astype(np.uint8)
    red=((H<8)|(H>168))&(S>120)&(V>70);green=(H>38)&(H<95)&(S>80)&(V>45)
    orange=(H>=8)&(H<26)&(S>175)&(V>150);other=(S>150)&(V>200)&~((H>=8)&(H<30));blue=(H>85)&(H<120)&(S>60)&(V>120)
    c=(red|green|orange|other|blue).astype(np.uint8);k=np.ones((3,3),np.uint8)
    return cv2.morphologyEx(icing,cv2.MORPH_OPEN,k),cv2.morphologyEx(c,cv2.MORPH_OPEN,k)
SPEC={'roof_left':[dict(t='log',blob=(317,325),c=0xd8424c,core='#3f9a3c'),dict(t='gum',blob=(542,781),c=0xf28a22)],
 'roof_right':[dict(t='mint',at=(611,455),d=.16,r=100),dict(t='gum',at=(122,356),d=.085,r=50,c=0x4b3552),
   dict(t='gum',blob=(179,634),c=0x86ad3c),dict(t='gum',blob=(1014,189),c=0xd83a3a,tall=.6),dict(t='gum',blob=(1023,279),c=0xf08a22,tall=.6),
   dict(t='skip',blob=(284,972),c=0xdc5a6a),dict(t='skip',blob=(362,879),c=0xc8424a),
   dict(t='stand',at=(89,878),len=.15,d=.075,lean=.38,r=70,c=0xe6a04a),dict(t='gum',blob=(38,1127),c=0xf08a22)]}
out={}
for f,items in SPEC.items():
    im=cv2.imread(T+f+'.jpg');icing,candy=masks(im)
    n,lab,st,_=cv2.connectedComponentsWithStats(candy,8)
    ice_h=cv2.distanceTransform(icing,cv2.DIST_L2,5)/PX
    rm=np.zeros(candy.shape,np.uint8);L=[]
    for it in items:
        o=dict(t=it['t'],c=it.get('c',0))
        if 'core' in it:o['core']=it['core']
        if 'blob' in it:
            x,y=it['blob'];i=lab[y,x]
            if i==0 or st[i,4]<1500:   # the centre can fall on a candy's pale core: take the biggest blob nearby
                win=lab[y-45:y+46,x-45:x+46];ids=[j for j in np.unique(win) if j and st[j,4]>=1500]
                if not ids:raise SystemExit(f'{f}: no blob at {it["blob"]}')
                i=max(ids,key=lambda j:st[j,4])
            m=(lab==i);ys,xs=np.where(m);pts=np.stack([xs,ys],1).astype(np.float64)
            cx,cy=pts.mean(0);cov=np.cov((pts-[cx,cy]).T);w,v=np.linalg.eigh(cov);ax=v[:,1]
            pr=(pts-[cx,cy])@ax;pc=(pts-[cx,cy])@v[:,0]
            o.update(x=round(cx/PX,4),z=round(cy/PX,4))
            if it['t']=='log':o.update(len=round((pr.max()-pr.min())/PX,4),d=round((pc.max()-pc.min())/PX*1.05,4),ax=[round(ax[0],3),round(ax[1],3)])
            else:o.update(d=round(np.sqrt(4*m.sum()/np.pi)/PX*1.08,4),tall=it.get('tall',1.15))
            rm|=cv2.dilate(m.astype(np.uint8),np.ones((9,9),np.uint8))
        else:
            x,y=it['at'];o.update(x=round(x/PX,4),z=round(y/PX,4),d=it['d'])
            if it['t']=='log':o.update(len=it['len'],ax=list(it['ang']))
            if it['t']=='stand':o.update(len=it['len'],lean=it['lean'])
            if it['t']=='gum':o.update(tall=it.get('tall',1.15))
            cv2.circle(rm,(x,y),it['r'],1,-1)
        X,Y=int(o['x']*PX),int(o['z']*PX);o['base']=round(float(min(.018,ice_h[Y,X]*1.0)),4)
        if it['t']!='skip':L.append(o)   # skip: candy seen from above that is modelled elsewhere (the chimney-top logs)
    cv2.imwrite(T+f+'_candy_mask.png',rm*255)
    out[f]=L
json.dump(out,open(T+'roof_candy.json','w'),indent=1)
print(json.dumps(out)[:1500])
