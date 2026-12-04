import json,os,sys,io,time,urllib.request
from PIL import Image,ImageDraw,ImageFont,ImageOps
HERE=os.path.dirname(os.path.abspath(__file__))
F=lambda n,s: ImageFont.truetype(os.path.join(HERE,n),s)
W,Hh=1000,1500; PH=1000
THEME={'CHRISTMAS PRINTABLE':((28,95,62),(28,95,62)),'CHRISTMAS RECIPE':((176,38,38),(28,95,62)),'VALENTINE PRINTABLE':((196,62,98),(196,62,98)),'2027 PRINTABLE':((40,62,96),(40,62,96))}
DEF=((178,62,40),(178,62,40))
def fetch(p,cache):
    fn=os.path.join(cache,p.split('/')[1]+'.jpg')
    if not os.path.exists(fn):
        rr,iid,h=p.split('/')
        for size in ('il_fullxfull','il_1588xN','il_794xN'):
            u=f'https://i.etsystatic.com/54796013/r/il/{rr}/{iid}/{size}.{h}.jpg'
            try:
                req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
                open(fn,'wb').write(urllib.request.urlopen(req,timeout=60).read()); break
            except Exception as e: print('retry',u,e); time.sleep(1)
    return fn
def wrap(d,text,font,maxw):
    words=text.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur)
    if len(lines)==2:
        best=None
        for i in range(1,len(words)):
            a,b=' '.join(words[:i]),' '.join(words[i:])
            m=max(d.textlength(a,font=font),d.textlength(b,font=font))
            if m<=maxw and (best is None or m<best[0]): best=(m,[a,b])
        if best: lines=best[1]
    return lines
def render(p,src,out):
    im=Image.open(src).convert('RGB')
    im=ImageOps.fit(im,(W,PH),Image.LANCZOS,centering=(0.5,0.45))
    c=Image.new('RGB',(W,Hh),(250,244,236)); c.paste(im,(0,0)); d=ImageDraw.Draw(c)
    badge,ink=THEME.get(p['sub'],DEF)
    # title
    size=96
    while True:
        f=F('CrimsonText-SemiBold.ttf',size); lines=wrap(d,p['head'],f,W-140)
        if len(lines)<=3 and all(d.textlength(l,font=f)<=W-140 for l in lines): 
            if len(lines)<=2 or size<=78: break
        size-=4
        if size<52: break
    lh=int(size*1.08); total=lh*len(lines)
    top=PH+60+(300-total)//2
    for i,l in enumerate(lines): d.text((W/2,top+i*lh+lh/2),l,font=f,fill=ink,anchor='mm')
    # badge
    bf=F('Montserrat-Bold.ttf',34); tw=d.textlength(p['sub'],font=bf); bw=tw+90
    d.rounded_rectangle((W/2-bw/2,PH-38,W/2+bw/2,PH+38),38,fill=badge)
    d.text((W/2,PH),p['sub'],font=bf,fill='white',anchor='mm')
    d.line((W/2-60,1405,W/2+60,1405),fill=badge,width=3)
    d.text((W/2,1442),'TheKitchenPage  •  on Etsy',font=F('CrimsonText-Italic.ttf',40),fill=(95,90,85),anchor='mm')
    c.save(out,quality=88,optimize=True,progressive=True)
if __name__=='__main__':
    pins=json.load(open(os.path.join(HERE,'pins.json')))
    outd=sys.argv[1] if len(sys.argv)>1 else 'pins'; cache=sys.argv[2] if len(sys.argv)>2 else '/tmp/src'
    os.makedirs(outd,exist_ok=True); os.makedirs(cache,exist_ok=True); bad=[]
    for p in pins:
        try: render(p,fetch(p['img'],cache),os.path.join(outd,p['lid']+'.jpg'))
        except Exception as e: bad.append(p['lid']); print('FAIL',p['lid'],e)
    print('done',len(pins)-len(bad),'failed',bad)
