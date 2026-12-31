"""Exporta as abas da planilha e as séries usadas no vídeo para CSV."""
import csv,os,datetime as D
from retratos import RAIZ,wb,K,share
from gerar_video import FEM
def grava(n,linhas):
    with open(os.path.join(RAIZ,'dados',n),'w',newline='',encoding='utf-8') as f: csv.writer(f,lineterminator='\n').writerows(linhas)
f=lambda c:'' if c is None else c.date().isoformat() if isinstance(c,D.datetime) else c
ABAS={'Síntese':'sintese','Lula 4 (anunciados)':'lula4_anunciados','UF por governo':'uf_por_governo','Partido por governo':'partido_por_governo','Nomeações':'nomeacoes','Pessoas':'pessoas','Método':'metodo'}
assert set(ABAS)==set(wb.sheetnames)
for a,n in ABAS.items():
    L=[[f(c) for c in r] for r in wb[a].iter_rows(values_only=True) if any(c is not None for c in r)]
    if a in('Síntese','UF por governo','Partido por governo'): L=L[2:]
    grava(n+'.csv',L)
uf=[['governo','data','uf','ministros','base_com_uf','participacao']];ge=[['governo','data','mulheres','titulares','participacao']]
for (g,d,k),(_,_,w,n) in zip(K,FEM):
    s,q,_n=share(k);assert _n==n
    uf+=[[g,d.date(),u,k[u],q,round(v,4)] for u,v in sorted(s.items(),key=lambda x:(-x[1],x[0]))]
    ge.append([g,d.date(),w,n,round(w/n,4)])
grava('serie_uf_semestral.csv',uf);grava('serie_genero_semestral.csv',ge)
