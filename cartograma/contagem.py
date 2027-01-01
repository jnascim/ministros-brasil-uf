"""Contagem de ministros por UF (Sarney a Lula 3 + anunciados para Lula 4) e população do Censo 2022."""
import csv,os,collections
AQUI=os.path.dirname(os.path.abspath(__file__));DADOS=os.path.join(AQUI,'..','dados');ENT=os.path.join(AQUI,'entradas')
ler=lambda *p:csv.DictReader(open(os.path.join(*p),encoding='utf-8'))
REG=dict(N="AM PA AC RR TO AP RO",NE="BA PE CE MA AL PI RN PB SE",SE="SP RJ MG ES",S="RS PR SC",CO="GO DF MS MT")
IB={11:'RO',12:'AC',13:'AM',14:'RR',15:'PA',16:'AP',17:'TO',21:'MA',22:'PI',23:'CE',24:'RN',25:'PB',26:'PE',27:'AL',28:'SE',29:'BA',31:'MG',32:'ES',33:'RJ',35:'SP',41:'PR',42:'SC',43:'RS',50:'MS',51:'MT',52:'GO',53:'DF'}
c=collections.Counter(r['UF'] for r in ler(DADOS,'pessoas.csv'))
# recontagem independente, a partir das nomeações
d=collections.Counter(u for _,_,u in {(r['Nome'],g,r['UF']) for r in ler(DADOS,'nomeacoes.csv') if r['Conta nos totais']=='Sim' for g in r['Governo(s)'].split(', ')})
tab={r['UF']:int(r['Total']) for r in ler(DADOS,'uf_por_governo.csv')}
UF=list(IB.values()); n={u:c[u] for u in UF}
assert all(tab[u]==n[u]==d[u] for u in UF)
l4=collections.Counter(r['UF'] for r in ler(DADOS,'lula4_anunciados.csv'))
n={u:n[u]+l4[u] for u in UF}
pop={r['uf']:int(r['populacao']) for r in ler(ENT,'populacao_censo2022.csv')}
T=sum(n.values()); P=sum(pop.values())
