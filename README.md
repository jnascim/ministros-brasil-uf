# De onde vêm os ministros (1985–2027)

Base dos ministros de Estado do Brasil por gênero, UF e partido, de Sarney aos nomes anunciados para Lula 4, e o vídeo que mostra a participação das UFs ao longo dos 13 governos.

![Participação das UFs nos ministérios, de Sarney a Lula 4](imagens/quadro_final.png)

Vídeo: [`video/ministros-por-uf-1985-2027.mp4`](video/ministros-por-uf-1985-2027.mp4) (1080×1350, 60 fps, 69 s, sem áudio).

## Cartograma

![Estados no tamanho de sua presença nos ministérios](imagens/cartograma_uf.png)

Cada quadrado é um ministro titular em um governo, de Sarney a Lula 3, mais os nomes anunciados para Lula 4: 731 com UF identificada. Cada pessoa conta uma vez por governo. A cor indica ministros por milhão de habitantes (Censo 2022). As áreas são exatas; os contornos são deformados para caber nelas, e alguns Estados vizinhos deixam de se tocar.

### Só Lula 4

![Os ministros de Lula 4 por Estado](imagens/cartograma_lula4.png)

Cada quadrado é um dos 41 nomes anunciados, com a pasta. O símbolo roxo marca as 10 pastas ocupadas por mulheres. A cor usa escala logarítmica, e a posição dos Estados é aproximada.

## Dados (`dados/`)

| Arquivo | Conteúdo |
|---|---|
| `ministros_1985-2027.xlsx` | Planilha completa, com todas as abas |
| `nomeacoes.csv` | 851 registros: pasta, gênero, UF, partido, datas, situação e observações |
| `pessoas.csv` | Uma linha por pessoa e governo (713) |
| `lula4_anunciados.csv` | 41 nomes anunciados em 30/12/2026 |
| `sintese.csv`, `uf_por_governo.csv`, `partido_por_governo.csv` | Totais por governo |
| `metodo.csv` | Critérios, fontes e lacunas da base |
| `serie_uf_semestral.csv`, `serie_genero_semestral.csv` | Séries usadas no vídeo |

## Método

- **Vídeo:** titulares em exercício, em retratos a cada seis meses, aproximadamente, com interpolação entre eles. O primeiro retrato é de 45 dias após o início do governo e o último, de 30 dias antes do fim. Os percentuais diferem da `sintese.csv`, que soma todos os titulares de cada governo.
- **UF:** a do mandato eletivo ou, sem mandato, a de nascimento; o critério completo está em `metodo.csv`. Os percentuais por UF excluem ministros sem UF identificada ou nascidos no exterior.
- **Mulheres:** percentual sobre todos os titulares em exercício.
- **Lula 4:** nomes anunciados, com posse marcada para 05/01/2027. São 41, todos com UF identificada.

## Limitações

A base parte das listas de gabinete da Wikipédia e de biografias da Wikipédia e do Wikidata, com conferência parcial em outras fontes. Não foi conferida linha a linha no Diário Oficial e pode ter omissões.

## Como gerar

Requer Python 3 e macOS (o vídeo usa a fonte Rockwell do sistema, que não está incluída aqui).

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

```bash
.venv/bin/python exportar_csv.py
```

```bash
.venv/bin/python gerar_video.py ministros.mp4
```

Para um quadro avulso (instante em segundos): `python gerar_video.py quadro 40 quadro.png`.

Para o cartograma (requer também o Google Chrome; o `grade.py` só é necessário se os dados mudarem):

```bash
.venv/bin/pip install -r cartograma/requirements.txt
```

```bash
.venv/bin/python cartograma/grade.py ministros
```

```bash
.venv/bin/python cartograma/gerar_cartograma.py
```

```bash
.venv/bin/python cartograma/gerar_cartograma_lula4.py
```

Se as contagens mudarem, revise também os textos e as comparações escritos nos dois scripts e, no de Lula 4, a grade desenhada à mão (`GRADE`).

## Créditos

Textos e dados derivados da Wikipédia (CC BY-SA 4.0) e do Wikidata (CC0). As fotos têm licenças próprias, listadas em [`fotos/CREDITOS.md`](fotos/CREDITOS.md).

O cartograma segue o modelo visual de “Brazil’s Economy”, de Josep Ferrer (databites.tech). Malha das UFs e população: IBGE.
