"""Desenha os quadros e gera o vídeo.

Uso: python gerar_video.py saida.mp4 [processos]
     python gerar_video.py quadro 40 quadro.png
"""
import sys,os,subprocess,numpy as np,functools
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from retratos import RAIZ,wb as _wb,K,G,NE,share,snap,dt,END
import datetime as D
W,H,FPS=1080,1350,60
X0,X1,SX0,SX1,Y0,CH=88,940,948,1048,178,800
INK=(22,22,27);BG=(253,253,253);GR=(128,130,137)
def yr(d):
    a=D.datetime(d.year,1,1);return d.year+(d-a).total_seconds()/((D.datetime(d.year+1,1,1)-a).total_seconds())
B=[('SP','SP',(37,99,220)),('RJ','RJ',(84,143,240)),('MG','MG',(26,64,150)),
   ('RS','RS',(224,163,35)),('PR','PR',(190,128,14)),('DEM','Demais UFs',(211,213,218)),
   ('ONE','Outros NE',(247,150,128)),('CE','CE',(238,104,78)),('PE','PE',(214,48,34)),('BA','BA',(150,24,22))]
DARK={'RS','PR','DEM','ONE'}
own={b[0] for b in B}
LC={'DEM':(112,114,122),'ONE':(222,98,72),'RS':(190,130,10),'PR':(150,98,8)}
def vec(k):
    sh,q,n=share(k);o={b[0]:0. for b in B}
    for u,v in sh.items(): o[u if u in own else ('ONE' if u in NE else 'DEM')]+=v
    return [o[b[0]] for b in B]
T0=yr(dt('1985-03-15'));L4=yr(END);T1=L4+1.3
kt=[];kv=[]
for i,(g,_) in enumerate(G):
    ks=[(yr(d),vec(k)) for gg,d,k in K if gg==g]
    a=T0 if i==0 else yr(dt(G[i][1]))+.004
    b=T1 if i==12 else yr(dt(G[i+1][1]))-.004
    ks=[(a,ks[0][1])]+(ks if i<12 else [])+[(b,ks[-1][1])]
    kt+=[x for x,_ in ks];kv+=[v for _,v in ks]
kt=np.array(kt);kv=np.array(kv)
def pchip(x,y):
    h=np.diff(x);d=np.diff(y)/h;m=np.zeros(len(x))
    for i in range(1,len(x)-1):
        if d[i-1]*d[i]>0:
            a=2*h[i]+h[i-1];b=h[i]+2*h[i-1];m[i]=(a+b)/(a/d[i-1]+b/d[i])
    def f(t):
        t=np.clip(t,x[0],x[-1]);i=np.clip(np.searchsorted(x,t,'right')-1,0,len(h)-1);s=(t-x[i])/h[i]
        return y[i]*(2*s**3-3*s**2+1)+h[i]*m[i]*(s**3-2*s**2+s)+y[i+1]*(3*s**2-2*s**3)+h[i]*m[i+1]*(s**3-s**2)
    return f
F=[pchip(kt,kv[:,j]) for j in range(len(B))]
def vals(t):
    v=np.clip(np.stack([f(np.asarray(t,float)) for f in F],-1),0,1);return v/v.sum(-1,keepdims=True)
GS=[yr(dt(s)) for g,s in G]+[T1]
INFO=[('José Sarney','1985–1990','sarney','*Minas* sai na frente; o %Nordeste% tem um terço.'),
('Fernando Collor','1990–1992','collor','*Rio de Janeiro* dispara e o %Nordeste% encolhe.'),
('Itamar Franco','1992–1994','itamar','*Minas* e *Rio* dividem a liderança.'),
('Fernando Henrique Cardoso','1º mandato · 1995–1998','fhc','*São Paulo* toma a ponta, com mais de um terço.'),
('Fernando Henrique Cardoso','2º mandato · 1999–2002','fhc','*São Paulo* passa de 40% em 2002.'),
('Luiz Inácio Lula da Silva','1º mandato · 2003–2006','lula1','*São Paulo* recua; %Bahia% e %Ceará% ganham espaço.'),
('Luiz Inácio Lula da Silva','2º mandato · 2007–2010','lula1','*Rio* ultrapassa *São Paulo*.'),
('Dilma Rousseff','1º mandato · 2011–2014','dilma','#Rio Grande do Sul# vira a segunda força.'),
('Dilma Rousseff','2º mandato · 2015–2016','dilma','*São Paulo* volta a um terço.'),
('Michel Temer','2016–2018','temer','*São Paulo* encolhe; %Pernambuco% chega a 17%.'),
('Jair Bolsonaro','2019–2022','bolsonaro','Nenhum ministro do %Nordeste% no primeiro ano.'),
('Luiz Inácio Lula da Silva','3º mandato · 2023–2026','lula3','%Pernambuco% vira a segunda força.'),
('Luiz Inácio Lula da Silva','4º mandato · 41 nomes anunciados','lula3','%Nordeste% larga com 39%; *São Paulo*, com 34%.')]
PC={'*':(37,99,220),'%':(204,44,32),'#':(178,118,8)}
RK='/System/Library/Fonts/Supplemental/Rockwell.ttc'
_n={ImageFont.truetype(RK,20,index=i).getname()[1]:i for i in range(4)}
RB,RR=_n['Bold'],_n['Regular']
# mulheres: titulares em exercício (todos, inclusive sem UF), no mesmo retrato semestral
_S=[(q[0],q[6],q[7] if isinstance(q[7],D.datetime) else END,q[3]) for q in _wb['Nomeações'].iter_rows(min_row=2,values_only=True) if q[0] and q[9]=='Sim']
def women(d):
    p={n:g for n,a,b,g in _S if a<=d<b};assert set(p.values())<={'Homem','Mulher'},p
    return sum(g=='Mulher' for g in p.values()),len(p)
_l4=[q[2] for q in _wb['Lula 4 (anunciados)'].iter_rows(min_row=2,values_only=True) if q[0]]
FEM=[(g,yr(d),*women(d)) for g,d,k in K[:-1]]+[('Lula 4',L4,_l4.count('Mulher'),len(_l4))]
def fem(i,t):
    ks=[f for f in FEM if f[0]==G[i][0]];p=[f for f in ks if f[1]<=t+1e-9]
    return (p[-1] if p else ks[0])[2:]
ROXO=(122,62,158)
@functools.lru_cache(None)
def font(s,w=700):
    return ImageFont.truetype(RK,s,index=RB if w>=600 else RR)
# fotos 4:5, com corte pelo rosto (cx,topo,largura relativos)
PY=1072
CROP=dict(sarney=(.47,.0,.80),collor=(.48,.0,.80),itamar=(.48,.0,.86),fhc=(.50,.06,.72),lula1=(.47,.15,.66),dilma=(.48,.03,.74),temer=(.50,.03,.76),bolsonaro=(.52,.0,.86),lula3=(.50,.04,.76))
PW,PH=128,160
@functools.lru_cache(None)
def photo(n):
    im=Image.open(os.path.join(RAIZ,'fotos',f'{n}.jpg')).convert('RGB');w,h=im.size;c,t,r=CROP[n];cw=w*r;ch=cw*1.25
    if t*h+ch>h: ch=h*(1-t);cw=ch/1.25
    x=min(max(c*w-cw/2,0),w-cw);im=im.resize((PW,PH),Image.LANCZOS,box=(x,t*h,x+cw,t*h+ch))
    m=Image.new('L',(PW*4,PH*4),0);ImageDraw.Draw(m).rounded_rectangle((0,0,PW*4-1,PH*4-1),40,fill=255)
    return im,m.resize((PW,PH),Image.LANCZOS)
def mix(c,a,bg=BG): return tuple(int(round(b+(x-b)*a)) for x,b in zip(c,bg))
def ease(x): x=min(max(x,0),1);return x*x*(3-2*x)
def lay(txt,f,maxw):
    # retorna linhas de [(palavra,cor)]
    out=[];col=INK;ws=[]
    for w in txt.split(' '):
        segs=[];cur=''
        for ch in w:
            if ch in PC and not (ch=='%' and cur[-1:].isdigit()):
                if cur: segs.append((cur,col));cur=''
                col=INK if col==PC[ch] else PC[ch]
            else: cur+=ch
        if cur: segs.append((cur,col))
        ws.append(segs)
    sp=f.getlength(' ');ln=[];x=0
    for s in ws:
        l=sum(f.getlength(a) for a,_ in s)
        if ln and x+sp+l>maxw: out.append(ln);ln=[];x=0
        x+=(sp if ln else 0)+l;ln.append(s)
    out.append(ln);return out
def rich(d,x,y,txt,f,maxw,lh,a):
    ls=lay(txt,f,maxw)
    for ln in ls:
        cx=x
        for s in ln:
            for t,c in s: d.text((cx,y),t,font=f,fill=mix(c,a),anchor='ls');cx+=f.getlength(t)
            cx+=f.getlength(' ')
        y+=lh
    return y
# ---- roteiro (segundos)
TE=2.8;CO=.5;RUN=50.0;LT=2.2;HOLD=3.5;ZO=1.4;END_=9.0
S1=TE+CO;S2=S1+RUN;S3=S2+LT;S4=S3+HOLD;S5=S4+ZO;TOT=S5+END_;WIN=10.
CC=['%Nordeste%: 39%, a maior fatia já vista em início de governo.','*São Paulo* segue em primeiro, com 34%.']
def frontier(s):
    if s<S2: return T0+(L4-T0)*(s-S1)/RUN
    return L4+(T1-L4)*ease((s-S2)/LT)
FT=['Titulares em exercício, um retrato por semestre. UF do mandato eletivo ou, sem mandato, de nascimento;',
'percentuais por UF só com UF identificada. Mulheres: sobre o total de titulares. Lula 4: anunciados até 30/12/2026.',
'NE = Nordeste. Fonte: base própria (Wikipédia e Wikidata). Fotos oficiais: Presidência da República, Agência Brasil',
'e EBC, via Wikimedia Commons (CC BY e CC BY-SA).']
def pill(im,x,y,w,h,c):
    m=Image.new('L',(int(w*4),h*4),0);ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),h*2,fill=255)
    m=m.resize((max(1,round(w)),h),Image.LANCZOS);im.paste(c,(round(x),round(y)),m)
def frame(s):
    pale=np.zeros(len(B));la=1.;over=False;head=1
    if s<TE: top,win,fr,h=T0,T1-T0,T1,CH;over=True;la=ease((TE-s)/.4)
    elif s<S1:
        p=ease((s-TE)/CO);top,win,fr=T0,(T1-T0),T1;h=CH*(1-p);la=0;over=True
    elif s<S4:
        fr=frontier(s);el=max(fr-T0,1e-3);h=CH*ease(.02+(s-S1)/2.2);win=min(el,WIN);top=fr-win
    else:
        p=ease((s-S4)/ZO);fr=T1;h=CH;win=WIN+(T1-T0-WIN)*p;top=T1-win;over=True;la=1
        u=s-S5
        fade=ease(u/.5)*(1-ease((u-6)/.6));sp=1-ease((u-3)/.5)
        for j,b in enumerate(B):
            if b[0] in('ONE','CE','PE','BA'): pale[j]=0
            elif b[0]=='SP': pale[j]=.75*fade*sp
            else: pale[j]=.75*fade
    img=np.empty((H,W,3),np.float32);img[:]=BG
    hh=int(round(h));spyr=h/win if s<S1 and s>=TE else CH/win if h>=CH-.5 else h/win
    if s>=TE and s<S1: spyr=CH/win;top=T1-h/spyr if False else top
    cols=[np.array(mix(b[2],1-pale[j]),np.float32) for j,b in enumerate(B)]
    if hh>0:
        ys=np.arange(hh)+.5;v=vals(top+ys/spyr);e=X0+np.cumsum(v,-1)*(X1-X0)
        xs=(np.arange(X0,X1)+.5).astype(np.float32);e=e.astype(np.float32);row=np.empty((hh,X1-X0,3),np.float32);row[:]=cols[0];ln=np.zeros((hh,X1-X0),np.float32)
        for j in range(len(B)-1):
            q=xs[None]-e[:,j:j+1];row+=np.clip(q+.5,0,1)[...,None]*(cols[j+1]-cols[j])
            sl=np.gradient(e[:,j]) if hh>2 else np.zeros(hh);hw=(1.6 if win<14 else 1.6-.7*min(1,(win-14)/20))*np.sqrt(1+np.minimum(sl**2,60))
            wd=np.clip(np.minimum(e[:,j]-(e[:,j-1] if j else X0),X1-e[:,j])/3,0,1)
            np.maximum(ln,np.clip(hw[:,None].astype(np.float32)-np.abs(q)+.5,0,1)*wd[:,None].astype(np.float32),out=ln)
        row+=(255-row)*ln[...,None]
        img[Y0:Y0+hh,X0:X1]=row
    im=Image.fromarray(np.clip(img+.5,0,255).astype(np.uint8));d=ImageDraw.Draw(im,'RGBA')
    yy=lambda t:Y0+(t-top)*spyr
    # anos
    step=1 if win<5 else 2 if win<13 else 5 if win<26 else 10
    for y in range(1985,2028):
        g=[st for st in (1,2,5,10) if y%st==0]
        ok=y%step==0 or (y==1985 and False)
        py=yy(y)
        if ok and Y0+1<py<Y0+hh-1:
            d.line((X0,py,X1,py),fill=(255,255,255,45),width=2)
            if py>Y0+10 : d.text((X0-12,py+3),str(y),font=font(22,600),fill=mix(GR,min(1,(py-Y0-8)/16,max(0,(Y0+hh-py)/14))),anchor='rm')
    # governos
    cur=max(i for i in range(13) if GS[i]<=fr-1e-9) if fr>T0 else 0
    if s<S1: cur=-1
    for i,(g,_) in enumerate(G):
        a=max(yy(GS[i]),Y0);b=min(yy(GS[i+1]),Y0+hh)
        if b-a<3: continue
        on=i==cur;fc=INK if on else ((232,233,237) if i%2 else (220,222,227))
        d.rectangle((SX0,round(a),SX1,round(b)-(2 if b<Y0+hh-1 else 0)),fill=fc)
        if yy(GS[i])>Y0+1 : d.line((X0,yy(GS[i]),SX0-1,yy(GS[i])),fill=(255,255,255,235),width=4)
        sz=20 if b-a>=30 else 18 if b-a>=22 else 16
        if b-a>=17: d.text(((SX0+SX1)/2,(a+b)/2),g,font=font(sz if g!='Bolsonaro' else min(sz,18),750),fill='white' if on else (84,86,94),anchor='mm')
    if hh>0: d.line((X0-4,Y0+hh+1,SX1+3,Y0+hh+1),fill=INK,width=4)
    # rótulos das faixas na fronteira
    if hh>6 and la>0:
        v=vals(fr);e=np.concatenate([[0],np.cumsum(v)])*(X1-X0)+X0;yb=Y0+hh
        m=ease((s-S5)/.5) if s>S5 else 0
        def lab(cx,w,n,x,c,a,big=34):
            if a<=0: return
            c=mix(c,a);p=f'{x*100:.0f}%';ps=int(np.clip(w*.42,13,big));ns=int(np.clip(w*.3,13,21))
            while font(ps,800).getlength(p)>w-2 and ps>12: ps-=1
            nl=[n] if font(ns,700).getlength(n)<=w-4 or ' ' not in n else n.split(' ')
            while max(font(ns,700).getlength(q) for q in nl)>w-6 and ns>11: ns-=1
            d.text((cx,yb+34),p,font=font(ps,800),fill=c,anchor='ms')
            for i,q in enumerate(nl): d.text((cx,yb+57+i*(ns+1)),q,font=font(ns,700),fill=c,anchor='ms')
        for j,(k,n,c) in enumerate(B):
            w=e[j+1]-e[j];a=la*min(1,max(0,(w-17.5)/3))*(1-pale[j]*.8)
            if j>=6: a*=1-m
            lab((e[j]+e[j+1])/2,w,n,v[j],LC.get(k,c),a)
        if m: 
            lab((e[6]+X1)/2,X1-e[6],'Nordeste',v[6:].sum(),PC['%'],m)
    # cabeçalho
    f=font(60,800);t='De onde vêm os ';d.text((40,86),t,font=f,fill=INK,anchor='ls');d.text((40+f.getlength(t),86),'ministros',font=f,fill=PC['*'],anchor='ls')
    d.text((41,136),'Participação das UFs nos ministérios, da redemocratização a Lula 4',font=font(29,500),fill=(84,86,94),anchor='ls')
    # painel inferior
    if s<S1:
        rich(d,X0,1130,'De que estados saíram os ministros de 13 gabinetes?',font(44,800),940,56,min(1,(TE-s)/.4) if s<TE else 0)
    else:
        i=cur;g0=GS[i];tr=(s-S1)-(g0-T0)/(L4-T0)*RUN if i<12 else s-S2
        q=ease(tr/.35) if i else ease((s-S1)/.35)
        nm,per,ph,fa=INFO[i];pi=photo(ph)
        prev=INFO[i-1][2] if i else None
        if prev==ph: im.paste(pi[0],(X0,PY),pi[1])
        else:
            if prev: pp=photo(prev);im.paste(pp[0],(X0,PY),pp[1])
            im.paste(pi[0],(X0,PY),pi[1].point(lambda z:int(z*q)))
        tx=X0+PW+24;TW=850-tx;d=ImageDraw.Draw(im,'RGBA')
        out=ease((s-S4)/.4) if s>S4 else 0
        ylab=str(int(fr)) if fr<L4-1e-6 else 'jan. 2027'
        if out<1:
            fy=font(52,800);d.text((tx-2,PY+42),ylab,font=fy,fill=mix(INK,1-out),anchor='ls')
            d.text((tx+fy.getlength(ylab)+14,PY+42),per,font=font(20,500),fill=mix((98,100,108),q*(1-out)),anchor='ls')
            d.text((tx,PY+80),nm,font=font(29,800),fill=mix(INK,q*(1-out)),anchor='ls')
            rich(d,tx,PY+117,fa,font(25,700),TW,31,q*(1-out))
        if s>S4+.4:
            u=s-S5;z=ease((s-S4-.4)/.4)
            d.text((tx,PY+20),'Lula 4 · 41 nomes anunciados',font=font(21,500),fill=mix((98,100,108),z),anchor='ls')
            y=rich(d,tx,PY+58,CC[0],font(28,800),TW,34,ease(u/.4) if u>0 else 0)
            rich(d,tx,y+10,CC[1],font(28,800),TW,34,ease((u-3)/.4) if u>3 else 0)
        # marcador de gênero
        w,n=fem(i,fr);p=w/n;gx=882;gw=SX1-gx;ga=ease((s-S1)/.35)
        d.line((gx-18,PY+4,gx-18,PY+PH-4),fill=(222,223,228,int(255*ga)),width=2)
        d.text((gx,PY+20),'Mulheres',font=font(21,700),fill=mix(ROXO,ga),anchor='ls')
        d.text((gx-1,PY+70),f'{p*100:.0f}%',font=font(48,800),fill=mix(ROXO,ga),anchor='ls')
        pill(im,gx,PY+86,gw,12,mix((229,222,236),ga))
        if w: pill(im,gx,PY+86,max(12,gw*p),12,mix(ROXO,ga))
        d.text((gx,PY+124),f'{w} de {n}',font=font(19,500),fill=mix((98,100,108),ga),anchor='ls')
        d.text((gx,PY+147),'ministros' if i<12 else 'anunciados',font=font(19,500),fill=mix((98,100,108),ga),anchor='ls')
    for y,t in zip((1268,1289,1310,1331),FT): d.text((X0,y),t,font=font(16,500),fill=(112,114,122),anchor='ls')
    return im
def codifica(a,b,o):
    import imageio_ffmpeg
    p=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
      '-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-c:v','libx264','-threads','1','-preset','medium','-crf','17','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit('ffmpeg falhou')
if __name__=='__main__':
    if len(sys.argv)<2: raise SystemExit(__doc__)
    if sys.argv[1]=='quadro': frame(float(sys.argv[2])).save(sys.argv[3])
    else:
        import tempfile,imageio_ffmpeg
        from concurrent.futures import ProcessPoolExecutor
        n=int(sys.argv[2]) if len(sys.argv)>2 else 4;N=round(TOT*FPS)
        with tempfile.TemporaryDirectory() as t:
            seg=[os.path.join(t,f'{i}.mp4') for i in range(n)]
            with ProcessPoolExecutor(n) as ex: list(ex.map(codifica,[N*i//n for i in range(n)],[N*(i+1)//n for i in range(n)],seg))
            with open(os.path.join(t,'l.txt'),'w') as f: f.writelines(f"file '{s}'\n" for s in seg)
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-v','error','-f','concat','-safe','0','-i',os.path.join(t,'l.txt'),'-c','copy','-movflags','+faststart',sys.argv[1]],check=True)
