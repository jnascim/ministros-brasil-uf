"""Gera o cartograma em PNG a partir das grades em entradas/.
Uso: python gerar_cartograma.py [saida.png]
Requer o Google Chrome (caminho em CHROME) e a fonte Rockwell, que vem com o macOS; a Inter é carregada do Google Fonts.
"""
import os,sys,csv,pathlib,collections,subprocess,tempfile
from contagem import AQUI,ENT,n,pop,T,P,REG
from scipy.ndimage import label
import numpy as np
g=[r for r in csv.reader(open(os.path.join(ENT,'grade_ministros.csv')))]
c=collections.Counter(v for r in g for v in r if v); assert dict(c)==n,{u:(c[u],n[u]) for u in n if c[u]!=n[u]}
bad=[u for u in n if label(np.array(g)==u)[1]!=1]; assert not bad,(bad,[(i,"".join(v or ". " for v in g[i])) for i in range(6,11)])
L=[r for r in csv.reader(open(os.path.join(ENT,'grade_territorio.csv')))]
S=lambda k:sum(n[u] for u in REG[k].split())
assert T==728 and n['SP']==165 and S('NE')==171 and n['RJ']==S('N')+S('CO')+n['PR'] and n['MG']>S('N')+S('CO') and S('N')==32 and n['RS']==62 and n['RO']==n['AP']==1 and n['AM']==8 and n['BA']>S('CO')
m=T/P*1e6; R={u:n[u]/pop[u]*1e6 for u in n}
A=[(0.6,'B47F00'),(1.5,'DDA200'),(2.4,'FFD04A'),(m,'FFEBAF'),(4.2,'A9D9BB'),(5.0,'4DB377'),(6.6,'0F8A45')]
def col(v):
    v=min(max(v,.6),6.6)
    for (a,x),(b,y) in zip(A,A[1:]):
        if v<=b:
            f=(v-a)/(b-a); return '#'+''.join('%02x'%round(int(x[i:i+2],16)*(1-f)+int(y[i:i+2],16)*f) for i in(0,2,4))
INK='#0d2818'; o=[]
def draw(G,s,x0,y0,grid,bw,out=None):
    G=np.array(G,dtype=object);H,W=G.shape;at=lambda y,x:G[y,x] if 0<=y<H and 0<=x<W else ''
    for y in range(H):
        for x in range(W):
            if G[y,x]: o.append(f'<rect x="{x0+x*s:.2f}" y="{y0+y*s:.2f}" width="{s+.15}" height="{s+.15}" fill="{col(R[G[y,x]])}"/>')
    w='';b='';th=''
    for y in range(H+1):
        for x in range(W+1):
            for a,q,d in((at(y,x),at(y-1,x),f'M{x0+x*s:.2f} {y0+y*s:.2f}h{s}'),(at(y,x),at(y,x-1),f'M{x0+x*s:.2f} {y0+y*s:.2f}v{s}')):
                if a==q: w+=d if a else ''
                else:
                    b+=d
                    if out and (a in out)!=(q in out): th+=d
    if grid:o.append(f'<path d="{w}" stroke="#fff" stroke-opacity=".5" stroke-width=".7"/>')
    o.append(f'<path d="{b}" stroke="{INK}" stroke-width="{bw}" stroke-linecap="square"/>')
    if th:o.append(f'<path d="{th}" stroke="{INK}" stroke-width="2" stroke-linecap="square"/>')
def tx(x,y,s,sz,cls='i',an='middle',fill=INK,w=None,halo=None):
    h=f' stroke="{halo}" stroke-width="2.5" paint-order="stroke" stroke-linejoin="round"' if halo else ''
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" class="{cls}" text-anchor="{an}" fill="{fill}"'+(f' font-weight="{w}"' if w else '')+h+f'>{s}</text>')
xs_=[x for r_ in g for x,v in enumerate(r_) if v]; ys_=[y for y,r_ in enumerate(g) if any(r_)]; C=min(16,524/(max(xs_)-min(xs_)+1)); X0=784-(max(xs_)+1)*C; Y0=146-min(ys_)*C
draw(g,C,X0,Y0,True,1.3)
G=np.array(g,dtype=object)
def box(u,w,h):  # melhor posicao para caixa w x h celulas dentro da UF
    best=None;ys,xs=np.where(G==u);cy,cx=ys.mean()+.5,xs.mean()+.5
    for y in range(G.shape[0]-h+1):
        for x in range(G.shape[1]-w+1):
            if (G[y:y+h,x:x+w]==u).all():
                d=(y+h/2-cy)**2+(x+w/2-cx)**2
                if best is None or d<best[0]:best=(d,x+w/2,y+h/2)
    return best and (X0+best[1]*C,Y0+best[2]*C)
BIG={'SP':('São Paulo',20,38,['Quase o Nordeste','inteiro (171)'],9,6),'RJ':('Rio de Janeiro',15,26,['Igual a Norte, Centro-','Oeste e Paraná somados'],8,5),
 'MG':('Minas Gerais',14,24,['Mais que Norte e','Centro-Oeste juntos'],7,5),'RS':('Rio Grande do Sul',11,21,['Quase o dobro','do Norte (32)'],7,4)}
for u,(nm,a,b_,sub,w,h) in BIG.items():
    x,y=next(q for q in (box(u,w-i,h-j) for j in range(3) for i in range(3)) if q); H=a+b_+len(sub)*9.5; y-=H/2; f='#fff' if R[u]>5 else INK; x+=3.05*C*(u=='RS'); y+=2.9*C*(u=='RS'); hc=col(R[u])
    tx(x,y+a*.8,nm,a,'p',fill=f,halo=hc); tx(x,y+a+b_*.78,n[u],b_,'p',fill=f,halo=hc)
    for i,s in enumerate(sub): tx(x,y+a+b_+7+i*9.5,s,7.8,w=600,fill=f,halo=hc)
call={'RR','AP','RO','MS'}
for u in n:
    if u in BIG or u in call: continue
    two=next((q for q in(box(u,3,2),box(u,2,2)) if q),None) if n[u]>=7 else None
    if two:
        z=1.25 if n[u]>20 else 1
        tx(two[0],two[1]-2.5,u,7.5*z,w=600,halo=col(R[u])); tx(two[0],two[1]+8*z,n[u],10.5*z,'p',halo=col(R[u]))
    else:
        q=box(u,3,1) or box(u,2,1); assert q,u
        tx(q[0],q[1]+3.2,f'{u} <tspan class="p" font-size="9.5">{n[u]}</tspan>',7.5,w=600,halo=col(R[u]))
def callout(u,dx,dy,an,pick=0):
    ys,xs=np.where(G==u); i=pick; x=X0+(xs[i]+.5)*C;y=Y0+(ys[i]+.5)*C
    o.append(f'<path d="M{x} {y}L{x+dx} {y+dy}" stroke="{INK}" stroke-width=".8"/><circle cx="{x}" cy="{y}" r="2" fill="#fff" stroke="{INK}" stroke-width=".8"/>')
    ex=0 if an=='middle' else(4 if an=='start' else -4); ey=-4 if dy<0 and an=='middle' else(10 if an=='middle' else 3)
    tx(x+dx+ex,y+dy+ey,f'{u} <tspan class="p" font-size="10">{n[u]}</tspan>',8,an=an,w=600)
callout('RR',0,-16,'middle');callout('AP',0,-16,'middle');callout('RO',0,20,'middle');callout('MS',-22,0,'end',4)
# mapa por territorio
s=5.9;lx=24-5*s;ly=352-5*s
tx(24,338,'Os mesmos Estados, por território',11.5,'p','start')
draw(L,s,lx,ly,False,.6,set(REG['N'].split()))
o.append(f'<path d="M34 {ly+20.3*s:.0f}C14 480 18 545 38 585" stroke="{INK}" stroke-width=".9"/><path d="M29 {ly+21.6*s:.0f}L34 {ly+20.2*s:.0f}L36.5 {ly+21.9*s:.0f}" stroke="{INK}" stroke-width=".9"/>')
for i,t_ in enumerate(['O Norte (contornado) tem','45% do território, mas só','4% dos ministros']): tx(24,603+i*18,t_,14.5,'p','start')
# cabecalho
tx(16,72,'Ministros do Brasil',79,'p','start',w=700); o[-1]=o[-1].replace('<text','<text id="tt"')
tx(784,106,'Estados no tamanho de sua presença nos ministérios, não do território',20.5,'p','end',w=700); o[-1]=o[-1].replace('<text','<text id="st"')
for i,t_ in enumerate(['O mapa traz os ministros que passaram','pela Esplanada desde a redemocratização','(1985), incluindo os indicados por Lula','para seu quarto mandato (2027–2030).','','Cada quadrado é um ministro titular em','um governo: são 728. O Amazonas, maior','Estado em território, ocupa só 8.']): tx(18,140+i*12.6-(5 if i>4 else 0),t_,9.4,an='start')
tx(18,262,'Cor: ministros por milhão de habitantes',8.2,an='start',w=700)
o.append('<defs><linearGradient id="lg">'+''.join(f'<stop offset="{(a-.6)/6.0}" stop-color="#{x}"/>' for a,x in A)+'</linearGradient></defs>')
o.append(f'<rect x="36" y="268" width="140" height="8" fill="url(#lg)"/>'); mx=36+140*(m-.6)/6.0
o.append(f'<path d="M{mx:.1f} 265v14" stroke="{INK}" stroke-width="1"/>')
tx(33,275.5,'0,6',8.5,'p','end');tx(179,275.5,'6,6',8.5,'p','start');tx(mx,288,'Média do Brasil: 3,6',7.5,fill='#4a5a50')
# rodape
GR='#0F8A45';y=762
tx(18,y+12,'49%',36,'p','start',GR)
for i,t_ in enumerate(['dos ministros vêm de três','Estados: São Paulo, Rio de','Janeiro e Minas Gerais']): tx(106,y-8+i*12,t_,9,an='start')
tx(262,y+12,'1',36,'p','start',GR)
for i,t_ in enumerate(['único ministro desde 1985:','é o que têm, cada um,','Amapá e Rondônia']): tx(290,y-8+i*12,t_,9,an='start')
tx(452,y-5,'Maior presença por habitante',12.5,'p','start')
for i,t_ in enumerate(['Rio de Janeiro: 6,6 ministros por milhão de habitantes,','1,8 vez a média nacional. A menor é a de Rondônia: 0,6']): tx(452,y+9+i*12,t_,9,an='start')
o.append(f'<path d="M248 {y-20}v40M438 {y-20}v40" stroke="{INK}" stroke-width=".8"/><path d="M16 798H784" stroke="{INK}" stroke-width=".8"/>')
for i,t_ in enumerate(['Fonte: base De onde vêm os ministros (listas de gabinete e biografias da Wikipédia e do Wikidata); população do Censo 2022 (IBGE); malha do IBGE.',
 'Cada pessoa conta uma vez por governo; quem serviu em dois governos conta em ambos. UF do mandato eletivo ou, sem mandato, de filiação ou nascimento.',
 'Lula 4: nomes anunciados em 30/12/2026, com posse marcada para 05/01/2027. Fora do mapa: 18 registros sem UF localizada, 8 nascidos no exterior e',
 'interinos. No mapa por território, o DF foi arredondado para 1 quadrado. Modelo visual: “Brazil’s Economy”, de Josep Ferrer (databites.tech).']): tx(16,811+i*10,t_,7,an='start',fill='#4a5a50')
tx(784,811,'Dados abertos',7.5,an='end',w=700);tx(784,821,'github.com/jnascim/',7.5,an='end',w=700);tx(784,831,'ministros-brasil-uf',7.5,an='end',w=700)
svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 852" width="800" height="852" fill="none">'+''.join(o)+'</svg>'
html=('''<!doctype html><meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Inter:wght@400..800&display=block"><style>body{margin:0;background:#fff}svg{display:block}.p{font-family:Rockwell,"Roboto Slab",serif;font-weight:700;font-feature-settings:"lnum"}.i{font-family:Inter,sans-serif}</style>'''+svg+'''<script>document.fonts.ready.then(()=>{for(const[i,w]of[["tt",766],["st",700]]){const e=document.getElementById(i),f=+e.getAttribute("font-size");e.setAttribute("font-size",Math.min(f*w/e.getComputedTextLength(),i=="tt"?88:21))}})</script>''')
saida=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(AQUI,'..','imagens','cartograma_uf.png'))
CHROME=os.environ.get('CHROME','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    p=pathlib.Path(t,'pagina.html'); p.write_text(html,encoding='utf-8')
    subprocess.run([CHROME,'--headless','--disable-gpu',f'--user-data-dir={t}/perfil','--hide-scrollbars','--force-device-scale-factor=3','--window-size=800,852','--virtual-time-budget=8000',f'--screenshot={saida}',p.as_uri()],check=True,stderr=subprocess.DEVNULL)
print(saida)
