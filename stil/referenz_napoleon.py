import numpy as np, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,S=1920,1080,2; rng=np.random.default_rng(18)
y,x=np.mgrid[0:H,0:W].astype(np.float32)
def grad(stops):
    ys=np.array([s[0] for s in stops]); 
    return np.dstack([np.interp(y,ys,[s[1][i] for s in stops]) for i in range(3)])
a=grad([(0,(12,13,17)),(420,(33,31,34)),(640,(92,62,40)),(720,(120,80,44))])
def glow(cx,cy,rx,ry,col,k):
    global a
    g=np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2))[...,None]*k
    a=a*(1-g)+np.array(col)*g
glow(1280,660,520,170,(226,142,60),.85)
glow(430,210,190,190,(150,150,148),.35)
img=Image.fromarray(a.clip(0,255).astype(np.uint8)).resize((W*S,H*S),Image.BICUBIC)
def sc(p): return [(u*S,v*S) for u,v in p]
def soft(draw,blur,col,alpha=255):
    global img
    m=Image.new('L',(W*S,H*S),0); draw(ImageDraw.Draw(m))
    if blur: m=m.resize((W//2,H//2)).filter(ImageFilter.GaussianBlur(blur/2)).resize((W*S,H*S),Image.BILINEAR)
    if alpha<255: m=m.point(lambda v:v*alpha//255)
    img.paste(col,(0,0),m)
def poly(p,col): ImageDraw.Draw(img).polygon(sc(p),fill=col)
def rect(x0,y0,x1,y1,col): ImageDraw.Draw(img).rectangle([x0*S,y0*S,x1*S,y1*S],fill=col)
def ell(cx,cy,rx,ry,col): ImageDraw.Draw(img).ellipse([(cx-rx)*S,(cy-ry)*S,(cx+rx)*S,(cy+ry)*S],fill=col)
ell(430,210,62,62,(198,194,184)); ell(410,195,13,11,(178,174,166)); ell(448,232,17,15,(180,176,168))
# smoke
for i in range(46):
    t=i/46; cx=1180+rng.normal(0,110)+t*420; cy=600-t*460+rng.normal(0,30); r=45+t*110
    soft(lambda d:d.ellipse(sc([(cx-r,cy-r*.6),(cx+r,cy+r*.6)]),fill=255),26,(34,29,30),110)
# distant city
C=(52,34,30)
def dome(cx,base,w,h):
    rect(cx-w*.55,base-h,cx+w*.55,base,C)
    t=base-h
    pts=[(cx-w*.55,t),(cx-w*.9,t-w*.55),(cx-w*.7,t-w*1.1),(cx-w*.15,t-w*1.55),(cx,t-w*2.0),(cx+w*.15,t-w*1.55),(cx+w*.7,t-w*1.1),(cx+w*.9,t-w*.55),(cx+w*.55,t)]
    poly(pts,C); rect(cx-1.5,t-w*2.45,cx+1.5,t-w*1.9,C); rect(cx-8,t-w*2.3,cx+8,t-w*2.3+3,C)
xx=860
while xx<1760:
    w=rng.integers(30,80); h=rng.integers(25,75)
    rect(xx,710-h,xx+w,730,C); poly([(xx-4,710-h),(xx+w/2,710-h-22),(xx+w+4,710-h)],C)
    for k in range(3):
        if rng.random()<.6: rect(xx+10+k*18,720-h,xx+16+k*18,730-h,(236,160,70))
    xx+=w+4
for cx,h,w in [(960,90,20),(1090,150,30),(1190,200,38),(1285,140,28),(1420,110,24),(1560,160,26),(1670,80,18)]: dome(cx,712,w,h)
for cx in (1040,1240,1330,1500):
    for r,col,al in [(46,(236,130,45),150),(22,(255,200,110),200)]:
        soft(lambda d:d.ellipse(sc([(cx-r,690-r),(cx+r,690+r*.6)]),fill=255),18,col,al)
def ridge(base,amp,col,seed):
    r=np.random.default_rng(seed); xs=np.linspace(0,W,13); ys=base+r.normal(0,amp,13)
    X=np.linspace(0,W,200); Y=np.interp(X,xs,ys)
    k=np.ones(15)/15; Y=np.convolve(np.pad(Y,7,'edge'),k,'valid')
    poly(list(zip(X,Y))+[(W,H),(0,H)],col); return X,Y
ridge(722,9,(64,50,46),2)
X,Y=ridge(770,10,(46,42,45),5)
# marching column
for i,px in enumerate(range(90,1180,34)):
    px+=rng.integers(-7,8); b=np.interp(px,X,Y)+14+rng.integers(-3,4); s=.55+.25*px/1180; c=(19,18,21)
    lean=4
    poly([(px-9*s,b-48*s),(px+9*s,b-48*s),(px+13*s,b-16*s),(px-13*s,b-16*s)],c)
    ell(px+lean*s,b-57*s,8*s,9*s,c); rect(px-4*s,b-78*s,px+10*s,b-62*s,c)
    poly([(px-8*s,b-18*s),(px-2*s,b-18*s),(px-9*s,b),(px-14*s,b)],c); poly([(px+2*s,b-18*s),(px+8*s,b-18*s),(px+12*s,b),(px+7*s,b)],c)
    ImageDraw.Draw(img).line(sc([(px-6*s,b-28*s),(px+18*s,b-92*s)]),fill=c,width=int(3*S*s))
# foreground ridge
FG=[(0,930),(150,905),(330,915),(470,870),(560,835),(660,820),(760,826),(850,868),(960,925),(1150,975),(1450,995),(1920,960),(1920,1080),(0,1080)]
poly(FG,(27,26,29))
ImageDraw.Draw(img).line(sc(FG[:-2]),fill=(120,100,80),width=3*S)
# emperor, back view (feet at 825)
def figure(d,ox=0,oy=0):
    def P(p): d.polygon([((u+ox)*S,(v+oy)*S) for u,v in p],fill=255)
    def E(cx,cy,rx,ry): d.ellipse([(cx-rx+ox)*S,(cy-ry+oy)*S,(cx+rx+ox)*S,(cy+ry+oy)*S],fill=255)
    # boots
    P([(612,745),(645,745),(640,826),(603,828),(610,790)]); P([(668,745),(702,745),(708,790),(716,828),(678,826)])
    # coat
    P([(597,540),(625,518),(657,512),(690,518),(718,540),(726,600),(722,645),(752,755),(718,768),(668,760),(658,700),(648,762),(590,772),(552,757),(590,645),(588,600)])
    # collar, head
    P([(630,520),(636,490),(678,490),(686,520)]); E(657,478,27,30)
    # bicorne seen from behind
    P([(562,478),(580,452),(615,428),(657,416),(700,428),(736,452),(756,480),(718,466),(690,462),(657,466),(622,462),(596,466)])
m=Image.new('L',(W*S,H*S),0); figure(ImageDraw.Draw(m))
rim=m.copy(); img.paste((240,168,88),(0,0),m)
inner=ImageChops.multiply(m,ImageChops.offset(m,-5*S,2*S))
img.paste((11,11,13),(0,0),inner)
d=ImageDraw.Draw(img)
for p in [[(598,545),(594,610),(624,668),(652,676)],[(716,545),(720,610),(690,668),(662,676)]]:
    d.line(sc(p),fill=(38,35,36),width=4*S,joint='curve')
ell(657,678,17,11,(150,122,94))
d.line(sc([(657,700),(657,755)]),fill=(40,36,36),width=3*S)
for u in (606,708):
    ell(u,537,17,8,(176,140,82))
    for k in range(-12,13,6): rect(u+k-1,540,u+k+1,553,(150,118,70))
ell(657,440,7,7,(176,140,82))
# flag
rect(808,560,814,868,(14,13,15))
poly([(814,566),(880,556),(936,578),(990,566),(975,640),(925,652),(872,632),(814,646)],(30,29,36))
poly([(872,560),(936,578),(930,650),(872,632)],(176,164,142)); poly([(936,578),(990,566),(975,640),(930,650)],(128,46,38))
ell(811,556,9,9,(176,140,82))
img=img.resize((W,H),Image.LANCZOS)
# snow
for n,r,blur,al in [(620,1.1,0,120),(170,2.4,1,160),(28,6.5,4,100)]:
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    for _ in range(n):
        u,v=rng.uniform(0,W),rng.uniform(0,H); d.line([(u,v),(u-r*2.2,v+r*1.4)],fill=al,width=max(1,int(r*1.6)))
    if blur: m=m.filter(ImageFilter.GaussianBlur(blur))
    img.paste((222,218,210),(0,0),m)
a=np.array(img).astype(np.float32)
v=np.clip((((x-960)/1250)**2+((y-540)/760)**2),0,1)[...,None]
a=a*(1-.55*v)+rng.normal(0,2.2,(H,W,1))
img=Image.fromarray(a.clip(0,255).astype(np.uint8))
def font(n):
    f=subprocess.check_output(['fc-match','-f','%{file}',n]).decode(); return f
F=font('DejaVu Sans:bold')
S1=font('DejaVu Serif:bold')
def text(parts,f,size,cy,sp):
    global img
    ft=ImageFont.truetype(f,size); total=sum(ft.getlength(c)+sp for t,_ in parts for c in t)-sp
    for shadow in (True,False):
        cx=960-total/2
        layer=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(layer)
        for t,col in parts:
            for c in t:
                d.text((cx,cy+(5 if shadow else 0)),c,font=ft,fill=(0,0,0,220) if shadow else col,anchor='lm'); cx+=ft.getlength(c)+sp
        if shadow: layer=layer.filter(ImageFilter.GaussianBlur(6))
        img=Image.alpha_composite(img.convert('RGBA'),layer).convert('RGB')
text([('1812',(230,220,198))],S1,128,175,14)
text([('DER RÜCKZUG AUS ',(230,220,198)),('MOSKAU',(217,164,65))],F,48,990,3)
img.save('referenz_napoleon.png')
