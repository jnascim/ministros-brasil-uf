"""Cartograma só com os nomes anunciados para Lula 4: cada quadrado é um ministro, com pasta e nome.
Uso: python gerar_cartograma_lula4.py [saida.png]
A grade é desenhada à mão (GRADE) e conferida com dados/lula4_anunciados.csv. Mesmos requisitos do gerar_cartograma.py.
"""
import os,sys,csv,math,pathlib,collections,subprocess,tempfile
from contagem import AQUI,ENT,DADOS,ler,l4,pop,P,REG,UF
GRADE='''..  RR  PA  MA  CE  CE  RN
..  AC  ..  PI  CE  PB  PB
..  ..  ..  BA  PE  PE  PE
..  ..  ..  BA  BA  AL  AL
SP  SP  SP  MG  ES  ..  ..
SP  SP  SP  RJ  RJ  ..  ..
SP  SP  SP  RJ  RJ  ..  ..
SP  SP  SP  ..  ..  ..  ..
PR  SP  SP  ..  ..  ..  ..
RS  ..  ..  ..  ..  ..  ..'''
g=[[c if c!='..' else '' for c in l.split()] for l in GRADE.split('\n')]
L=list(ler(DADOS,'lula4_anunciados.csv')); T=len(L); n=dict(l4)
assert collections.Counter(v for r in g for v in r if v)==l4, 'a grade não corresponde à base'
ZERO=[u for u in UF if not l4[u]]; S=lambda k:sum(l4[u] for u in REG[k].split())
assert T==41 and n['SP']==14 and S('NE')==16 and S('SE')==20 and S('N')==3 and S('S')==2 and S('CO')==0 and n['MG']==1 and len(ZERO)==10
PASTA={'Casa Civil':'Casa Civil','Secretaria de Projetos':'Projetos|Estratégicos','Secretaria de Comunicação':'Comunicação|Social','Secretaria-Geral':'Secretaria-|Geral','Secretaria de Relações':'Relações|Institucionais',
'Advocacia':'AGU','Controladoria':'CGU','Gabinete':'Segurança|Institucional','Agricultura':'Agricultura','Cidades':'Cidades','Ciência':'Ciência e|Tecnologia','Comunicações':'Comunicações','Cultura':'Cultura','Defesa':'Defesa',
'Desenvolvimento Agrário':'Desenvolvi-|mento Agrário','Desenvolvimento e Assist':'Desenvolvi-|mento Social','Desenvolvimento, Ind':'Indústria e|Comércio','Direitos Humanos':'Direitos|Humanos','Direitos e Proteção':'Pessoa|Idosa','Educação':'Educação',
'Empreendedorismo':'Empreende-|dorismo','Esporte':'Esporte','Fazenda':'Fazenda','Gestão':'Gestão e|Inovação','Igualdade':'Igualdade|Racial','Integração':'Integração|Regional','Justiça':'Justiça','Meio Ambiente':'Meio|Ambiente','Minas':'Minas e|Energia',
'Mulheres':'Mulheres','Pesca':'Pesca','Planejamento':'Planeja-|mento','Portos':'Portos e|Aeroportos','Povos':'Povos|Indígenas','Previdência':'Previdência','Relações Ext':'Relações|Exteriores','Saúde':'Saúde','Segurança':'Segurança|Pública','Trabalho':'Trabalho','Transportes':'Transportes','Turismo':'Turismo'}
NOME={'Tomás Miguel Miné Ribeiro Paiva':'Tomás|Paiva','Vinícius Marques de Carvalho':'Vinícius|Carvalho','Marco Aurélio de Carvalho':'Marco Aurélio|de Carvalho','Jader Barbalho Filho':'Jader|Barbalho Filho','Luiz Carlos Trabuco':'Luiz Carlos|Trabuco','Pedro Lucas Fernandes':'Pedro Lucas|Fernandes','Benedita da Silva':'Benedita|da Silva'}
def pasta(p):
    k=[v for a,v in PASTA.items() if p.startswith(a)]; assert len(k)==1,(p,k); return k[0].split('|')
m=T/P*1e6; R={u:l4[u]/pop[u]*1e6 for u in UF}
lo,hi=min(R[u] for u in n),max(R[u] for u in n)
A=[(lo,'C48C00'),(math.sqrt(lo*m),'FFCB3F'),(m,'FFEBAF'),(m*(hi/m)**.35,'A9D9BB'),(m*(hi/m)**.65,'4DB377'),(hi,'0F8A45')]
pos=lambda v:math.log(v/lo)/math.log(hi/lo)
def col(v):
    if not v: return '#e9ebe9'
    for (a,x),(b,y) in zip(A,A[1:]):
        if v<=b*1.0001:
            f=math.log(v/a)/math.log(b/a); return '#'+''.join('%02x'%min(255,max(0,round(int(x[i:i+2],16)*(1-f)+int(y[i:i+2],16)*f))) for i in(0,2,4))
INK='#0d2818'; o=[]
def draw(G,s,x0,y0,grid,bw,out=()):
    H,W=len(G),len(G[0]); at=lambda y,x:G[y][x] if 0<=y<H and 0<=x<W else ''
    w=b=th=''
    for y in range(H+1):
        for x in range(W+1):
            if at(y,x): o.append(f'<rect x="{x0+x*s:.2f}" y="{y0+y*s:.2f}" width="{s+.15}" height="{s+.15}" fill="{col(R[at(y,x)])}"/>')
    for y in range(H+1):
        for x in range(W+1):
            for a,q,d in((at(y,x),at(y-1,x),f'M{x0+x*s:.2f} {y0+y*s:.2f}h{s}'),(at(y,x),at(y,x-1),f'M{x0+x*s:.2f} {y0+y*s:.2f}v{s}')):
                if a==q: w+=d if a else ''
                else:
                    b+=d
                    if (a in out)!=(q in out): th+=d
    if grid:o.append(f'<path d="{w}" stroke="#fff" stroke-opacity=".75" stroke-width="1"/>')
    o.append(f'<path d="{b}" stroke="{INK}" stroke-width="{bw}" stroke-linecap="square"/>')
    if th:o.append(f'<path d="{th}" stroke="{INK}" stroke-width="2" stroke-linecap="square"/>')
def tx(x,y,s,sz,cls='i',an='start',fill=INK,w=None,fit=None):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" class="{cls}" text-anchor="{an}" fill="{fill}"'+(f' font-weight="{w}"' if w else '')+(f' data-fit="{fit}"' if fit else '')+f'>{s}</text>')
ROXO='#7A3E9E'
def simbolo(x,y,r=7.5):
    o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{ROXO}" stroke="#fff" stroke-width="1"/><g stroke="#fff" stroke-width="{r*.17:.2f}" stroke-linecap="round"><circle cx="{x}" cy="{y-r*.2:.2f}" r="{r*.32:.2f}"/><path d="M{x} {y+r*.12:.2f}v{r*.55:.2f}M{x-r*.24:.2f} {y+r*.4:.2f}h{r*.48:.2f}"/></g>')
# mapa principal
C=74;X0=784-7*C;Y0=134
draw(g,C,X0,Y0,True,1.8)
fila={u:[r for r in L if r['UF']==u] for u in n}; visto=set()
for y,r in enumerate(g):
    for x,u in enumerate(r):
        if not u: continue
        q=fila[u].pop(0); f='#fff' if R[u]>m*(hi/m)**.8 else INK; cx,cy=X0+x*C+6,Y0+y*C
        if q['Gênero']=='Mulher': simbolo(X0+(x+1)*C-13,cy+12.5)
        if u not in visto: visto.add(u); tx(cx,cy+16,f'{u} {n[u]}',13,'p',fill=f)
        ps=pasta(q['Pasta anunciada']); nm=NOME.get(q['Nome'],q['Nome'].replace(' ','|',1)).split('|')
        for i,t in enumerate(ps): tx(cx,cy+30+i*9.6,t,9,'p',fill=f,fit=C-11)
        for i,t in enumerate(nm): tx(cx,cy+C-15+i*9,t,7.9,fill=f,w=500,fit=C-11)
assert not any(fila.values())
# sem ministro
x=X0+3*C+20;y=Y0+7*C+32
tx(x,y,'Dez UFs sem ministro',15,'p')
NM=dict(AM='Amazonas',AP='Amapá',RO='Rondônia',TO='Tocantins',SE='Sergipe',SC='Santa Catarina',GO='Goiás',MT='Mato Grosso',MS='Mato Grosso do Sul',DF='Distrito Federal')
for i,u in enumerate(NM): assert u in ZERO; tx(x+(i//5)*112,y+19+(i%5)*13.5,NM[u],9.4)
pz=sum(pop[u] for u in ZERO)/P; tx(x,y+96,f'Juntas, têm {pz*100:.0f}% da população do país.',9.4,w=700)
# coluna esquerda
for i,t in enumerate(['Cada quadrado é um dos 41 nomes','anunciados por Lula para o quarto','mandato (2027–2030), com a pasta','que vai ocupar. O tamanho de cada','Estado é o seu número de ministros.']): tx(18,146+i*13.2,t,9.8)
tx(18,232,'Cor: ministros por milhão de habitantes',8.2,w=700)
o.append('<defs><linearGradient id="lg">'+''.join(f'<stop offset="{pos(a):.4f}" stop-color="#{c}"/>' for a,c in A)+'</linearGradient></defs>')
o.append(f'<rect x="44" y="239" width="140" height="8" fill="url(#lg)"/>'); mx=44+140*pos(m)
o.append(f'<path d="M{mx:.1f} 236v14" stroke="{INK}"/>')
br=lambda v,k:f'{v:.{k}f}'.replace('.',',')
tx(40,246.5,br(lo,2),8.5,'p','end');tx(188,246.5,br(hi,1),8.5,'p');tx(mx,259,f'Média do Brasil: {br(m,1)} (escala logarítmica)',7.2,an='middle',fill='#4a5a50')
G2=[r for r in csv.reader(open(os.path.join(ENT,'grade_territorio.csv')))]
xs=[x for r in G2 for x,v in enumerate(r) if v]; ys=[y for y,r in enumerate(G2) if any(r)]
s=5.3;lx=18-min(xs)*s;ly=302-min(ys)*s
tx(18,292,'Por território (cinza: sem ministro)',11,'p')
draw(G2,s,lx,ly,False,.6,set(REG['CO'].split()))
# destaques
area=collections.Counter(v for r in G2 for v in r if v); co=sum(area[u] for u in REG['CO'].split())/sum(area.values()); assert round(co*100)==19,co
y=ly+(max(ys)+1)*s+22 
GR='#0F8A45'
def nota(y,a,ls):
    tx(18,y+24,a,30,'p',fill=GR)
    for i,t in enumerate(ls): tx(18,y+39+i*12.4,t,9.4)
nota(y-10,'0',['ministros do Centro-Oeste (contornado),','que tem 19% do território'])
M=sum(q['Gênero']=='Mulher' for q in L); assert M==10
ym=y+62
tx(18,ym+24,M,30,'p',fill=ROXO); simbolo(73,ym+13.5,10)
for i,t in enumerate([f'pastas com mulheres, {M/T*100:.0f}% do total,','marcadas com este símbolo no mapa']): tx(18,ym+39+i*12.4,t,9.4)
H0=Y0+10*C+16
# cabecalho
tx(16,66,'Os ministros de Lula 4',70,'p',w=700); o[-1]=o[-1].replace('<text','<text id="tt"')
tx(784,104,'Estados no tamanho de sua presença no gabinete anunciado',20,'p','end',w=700); o[-1]=o[-1].replace('<text','<text id="st"')
# rodape
y=H0+34
for x,a,dx,ls in((18,'16',52,['ministros do Nordeste (39%).','O Sudeste tem 20, dos quais','14 são de São Paulo']),(282,'1',28,['ministro de Minas Gerais, que tem','10% da população: a proporção','mais baixa entre os representados']),(520,'30',52,['dos 41 nomes, quase três em','cada quatro, vêm de São Paulo','ou do Nordeste'])):
    tx(x,y+12,a,34,'p',fill=GR)
    for i,t in enumerate(ls): tx(x+dx,y-9+i*12,t,9)
o.append(f'<path d="M264 {y-20}v40M502 {y-20}v40" stroke="{INK}" stroke-width=".8"/><path d="M16 {y+36}H784" stroke="{INK}" stroke-width=".8"/>')
for i,t in enumerate(['Nomes anunciados em 30/12/2026, com posse marcada para 05/01/2027. UF do mandato eletivo ou, sem mandato, de nascimento. População: Censo 2022 (IBGE).',
 'Fonte: base De onde vêm os ministros (imprensa, Wikipédia e Wikidata). AGU: Advocacia-Geral da União. CGU: Controladoria-Geral da União.',
 'Nomes de pastas abreviados. Modelo visual: “Brazil’s Economy”, de Josep Ferrer (databites.tech).']): tx(16,y+49+i*10,t,7,fill='#4a5a50')
for i,t in enumerate(['Dados abertos','github.com/jnascim/','ministros-brasil-uf']): tx(784,y+49+i*10,t,7.5,an='end',w=700)
HT=round(y+82)
html='''<!doctype html><meta charset=utf-8><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Inter:wght@400..800&display=block"><style>body{margin:0;background:#fff}svg{display:block}.p{font-family:Rockwell,"Roboto Slab",serif;font-weight:700}.i{font-family:Inter,sans-serif}</style>'''+f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {HT}" width="800" height="{HT}" fill="none">'+''.join(o)+'</svg>'+'''<script>document.fonts.ready.then(()=>{const a=(e,w,x)=>{const f=+e.getAttribute("font-size"),l=e.getComputedTextLength();e.setAttribute("font-size",Math.min(f*w/l,x))};a(tt,766,88);a(st,766,21);document.querySelectorAll("[data-fit]").forEach(e=>a(e,+e.dataset.fit,+e.getAttribute("font-size")))})</script>'''
saida=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(AQUI,'..','imagens','cartograma_lula4.png'))
CHROME=os.environ.get('CHROME','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    p=pathlib.Path(t,'pagina.html'); p.write_text(html,encoding='utf-8')
    subprocess.run([CHROME,'--headless','--disable-gpu',f'--user-data-dir={t}/perfil','--hide-scrollbars','--force-device-scale-factor=3',f'--window-size=800,{HT}','--virtual-time-budget=8000',f'--screenshot={saida}',p.as_uri()],check=True,stderr=subprocess.DEVNULL)
print(saida)
