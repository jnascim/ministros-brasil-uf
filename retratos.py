"""Retratos semestrais dos ministros titulares em exercício, por governo."""
import openpyxl,collections as C,datetime as D,json
import os
RAIZ=os.path.dirname(os.path.abspath(__file__))
wb=openpyxl.load_workbook(os.path.join(RAIZ,'dados','ministros_1985-2027.xlsx'),data_only=True)
dt=lambda s:D.datetime.fromisoformat(s)
END=dt('2027-01-05')
S=[]
for r in wb['Nomeações'].iter_rows(min_row=2,values_only=True):
    if r[0] and r[9]=='Sim':
        e=r[7] if isinstance(r[7],D.datetime) else END
        assert isinstance(r[7],D.datetime) or r[7]=='em exercício',r
        assert isinstance(r[6],D.datetime) and e>=r[6],r
        S.append((r[0],r[6],e,r[4]))
L4=C.Counter(r[3] for r in wb['Lula 4 (anunciados)'].iter_rows(min_row=2,values_only=True) if r[0])
G=[('Sarney','1985-03-15'),('Collor','1990-03-15'),('Itamar','1992-10-02'),('FHC 1','1995-01-01'),('FHC 2','1999-01-01'),('Lula 1','2003-01-01'),('Lula 2','2007-01-01'),('Dilma 1','2011-01-01'),('Dilma 2','2015-01-01'),('Temer','2016-05-12'),('Bolsonaro','2019-01-01'),('Lula 3','2023-01-01'),('Lula 4','2027-01-05')]
NE='AL BA CE MA PB PE PI RN SE'.split()
def snap(d): return C.Counter({p:u for p,a,b,u in S if a<=d<b}.values())
def share(k):
    n=sum(k.values()); q=n-k['Não localizada']-k['Exterior']
    return {u:v/q for u,v in k.items() if u not in('Não localizada','Exterior')},q,n
K=[]
for i,(g,s) in enumerate(G[:-1]):
    a=dt(s)+D.timedelta(45); b=dt(G[i+1][1])-D.timedelta(30)
    n=max(1,round((b-a).days/182.6))
    for j in range(n+1): 
        d=a+(b-a)*j/n; K.append((g,d.replace(hour=0,minute=0,second=0,microsecond=0),snap(d)))
K.append(('Lula 4',END,L4))
