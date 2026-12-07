# ♿ Cacilhas Sem Degraus

> A rota mais curta e a rota que consegues fazer.
> *Accessible routing for Cacilhas and central Almada (Portugal): compares the shortest walking route with the best route for wheelchairs, crutches, strollers and reduced mobility.*

**🌐 Experimenta online:** www.cacilhas-sem-degraus.eu


<p align="center">
  <img src="docs/demo.gif" alt="Demonstração: a ferramenta calcula a rota mais curta e a rota acessível, muda de perfil e mostra como a IA decide" width="820">
</p>

<p align="center"><sub>O botão <b>▶ Exemplo</b>, a troca de perfil e os 5 passos de <b>Ver como a IA decide</b>.</sub></p>

Projeto da unidade curricular **Fundamentos de Inteligência Artificial** (AI Expo, 16/12/2026) do CTeSP em Cibersegurança, no Instituto Piaget de Almada (2026/27). Versão da entrega final.

## Experimenta em 2 minutos

1. Abre **www.cacilhas-sem-degraus.eu** (no telemóvel ou no computador).
2. Toca em **▶ Exemplo**: a ferramenta calcula, para uma cadeira de rodas, o caminho da Rua Capitão Leitão (Almada) até ao cais de Cacilhas e mostra duas rotas: a mais curta a pé (laranja, 603 m, com um lanço de escadas) e a melhor para esse perfil (verde, 1048 m, sem escadas).
3. Escolhe outro perfil (muletas, carrinho de bebé…) e vê a rota verde mudar.
4. Toca em **Ver como a IA decide** e segue os 5 passos: o grafo, o custo de cada troço, a pesquisa a acontecer, a decisão e a comparação Dijkstra contra A*.
5. Experimenta com os teus pontos: escreve uma rua ou paragem em **A** e em **B**, ou toca no mapa.

### Capturas

| A rota acessível contra a mais curta | A pesquisa do Dijkstra a decidir |
|---|---|
| ![Rota acessível (verde) contra a mais curta a pé (laranja)](docs/rota.png) | ![Cruzamentos visitados pelo Dijkstra](docs/ia-dijkstra.png) |

![A decisão: as escadas custam infinito para a cadeira de rodas, por isso a IA escolhe a rota mais longa](docs/ia-decisao.png)

## A IA lá dentro

- **Modelo:** pesquisa num grafo com custos. A rede de ruas é um grafo (cruzamentos = nós, troços de rua = arestas) e a IA procura o caminho de **custo mínimo** com o **Dijkstra** (garante o caminho mais barato) e com o **A\*** (a mesma resposta, a explorar menos cruzamentos; a heurística é a distância em linha reta até ao destino, que nunca sobrestima porque o custo de cada troço é pelo menos a sua distância).
- **A IA decide, não aprende.** Não há treino nem aprendizagem automática neste projeto. Quem decide é o algoritmo de pesquisa, e o que muda a decisão é o **custo de cada troço para cada perfil** (escadas proibidas ou penalizadas, passeios estreitos, piso degradado, subidas, obstáculos reportados).
- **Dados:** (1) rede pedonal, escadas, paragens e locais do **OpenStreetMap** (Overpass API); (2) altitudes do **Open Topo Data** (modelo EU-DEM 25 m), para as subidas; (3) troços **confirmados a pé** pela equipa (`data/recolha.json`), que ganham aos dados do OpenStreetMap; (4) obstáculos reportados pelos utilizadores.
- **Limitações (honestas):** as velocidades e as penalizações de cada perfil são **estimativas nossas, ainda não calibradas** com medições; o OpenStreetMap quase nunca tem a largura dos passeios nem rampas, por isso muitos troços não estão verificados; o número de troços confirmados a pé aparece em **Sobre**. A ferramenta é um apoio e não substitui conhecer o local.

## Como pôr a correr (só com este README)

Precisas de **Python 3.9 ou mais recente**. Não é preciso instalar mais nada (só usa a biblioteca padrão). O mapa de fundo precisa de internet.

1. Descarrega o ZIP do projeto e extrai-o (ou `git clone` do repositório).
2. Abre um terminal **dentro da pasta extraída** (a que tem o `server.py`) e corre:
   - Linux ou macOS: `python3 server.py`
   - Windows: `py server.py`
3. Abre no browser **http://localhost:8000**. Já funciona com os dados que vêm no projeto (`data/osm.json`).
4. Para parar o servidor: `Ctrl + C` no terminal.

Opcional: `python3 fetch_osm.py` volta a descarregar os dados do OpenStreetMap (1 a 3 minutos, precisa de internet) e `python3 testes/paridade.py` corre o teste (precisa do Node.js).

A versão online (a do link acima) é a mesma ferramenta a correr só no browser, publicada no GitHub Pages.

## O problema

O caminho mais curto entre o barco de Cacilhas e a Avenida 25 de Abril tem escadas, passeios estreitos e subidas. Para quem anda de cadeira de rodas, de muletas ou com um carrinho de bebé, a rota "mais curta" do Google Maps muitas vezes não é possível de fazer.

## O que faz

- Compara lado a lado a **rota mais curta a pé** e a **melhor rota para o teu perfil**, com os minutos e metros de desvio.
- **6 perfis de mobilidade**: a pé, cadeira de rodas manual e elétrica, muletas ou andarilho, carrinho de bebé e mobilidade reduzida. Cada perfil tem a sua velocidade e as suas regras para escadas, passeios estreitos, passeios degradados e inclinação.
- **«Ver como a IA decide»**: uma visita guiada em 5 passos que mostra porque é IA e não só um mapa: o grafo, o custo de cada troço para o teu perfil, a pesquisa do Dijkstra a acontecer, a decisão (com as escadas evitadas marcadas) e a comparação com o A*.
- **Exemplo de um toque** (botão «▶ Exemplo»): do terminal de Cacilhas à Avenida 25 de Abril, em cadeira de rodas, para mostrar na banca em segundos.
- **Troços confirmados a pé**: o que a equipa verificou no local ganha aos dados do OpenStreetMap e aparece numa camada própria, com a contagem na janela «Sobre».
- **Reportar obstáculos** (carro no passeio, obras, buraco…): as rotas acessíveis passam a evitar esse troço.
- Pesquisa de paragens, ruas e locais, botão "a minha localização" e Street View.

## Como funciona

A rede pedonal vem do **OpenStreetMap** e é transformada num grafo, em que os nós são cruzamentos e as arestas são troços de rua. O custo de cada troço depende do perfil:

```
custo = distância × (1 + α·estreito + β·degradado)
        × penalização de escadas (proibido = ∞, evitar = ×4 a ×6)
        × 5 se houver um obstáculo reportado
        × penalização por inclinação (acima de 8% para cadeiras e carrinhos)
```

O tempo é calculado troço a troço: a velocidade do perfil, a função de Tobler nas subidas, o tempo nas escadas, a espera nos elevadores e o tempo de atravessar cada cruzamento. Todos os valores são **estimativas** e ainda vão ser calibradas com a recolha de dados a pé.

## Duas formas de correr

| | Versão online (GitHub Pages) | Servidor local (Python) |
|---|---|---|
| Motor de rotas | `static/motor.js`, no browser | `graph.py` |
| Obstáculos reportados | ficam só no teu browser | ficam em `data/reportes.json`, partilhados por quem usa o servidor |
| Precisa de instalar | nada | Python 3.9+ (só a biblioteca padrão) |

O `motor.js` é uma tradução do `graph.py`. O teste `testes/paridade.py` corre 300 pedidos de rota nas duas versões e confirma que os resultados são iguais. O site só é publicado se este teste passar.

### Zona coberta

Cacilhas, Ginjal, Almada Velha e o centro de Almada até à Praça S. João Baptista (cerca de 2,1 km x 2,1 km).
Os limites são os quatro números de `BBOX` no topo do `fetch_osm.py`; para mudar a zona, altera-os e volta a correr o script.

### Servidor local

```bash
python3 server.py           # abre http://localhost:8000
python3 fetch_osm.py        # opcional: volta a descarregar os dados do OpenStreetMap
python3 testes/paridade.py  # opcional: compara Python e JavaScript (precisa do Node.js)
```

Mapa de fundo da CARTO (opcional): copia `static/config.exemplo.js` para `static/config.js` e cola a chave. O `config.js` está no `.gitignore` e nunca vai para o GitHub.

## Segurança

O projeto foi feito num curso de cibersegurança, por isso teve estes cuidados:

- **Nenhuma chave no repositório**: a da CARTO fica num ficheiro local que é ignorado pelo git.
- **O servidor só aceita ligações do próprio PC** (127.0.0.1) e valida todos os parâmetros: tamanho do pedido, limites de α e β, tipos de obstáculo e texto com tamanho máximo.
- **Escrita atómica** do ficheiro de reportes, para que um erro a meio não o corrompa.
- **Proteção contra path traversal** nos ficheiros estáticos.
- O `fetch_osm.py` **nunca desliga a verificação dos certificados HTTPS**.

## Recolha a pé

Os dados do OpenStreetMap quase nunca dizem a largura do passeio, se há rampa ou o estado do piso. Por isso a equipa confirma os troços no local:

1. No telemóvel, abre **cacilhas-sem-degraus.eu/?recolha=1** (o modo de recolha não aparece aos visitantes).
2. Toca no troço onde estás e responde: degraus, rampa, elevador, largura livre do passeio (cm), piso degradado e uma nota.
3. Fica guardado no telemóvel, mesmo sem rede. No fim, carrega em **«Exportar recolha»**.
4. O ficheiro descarregado (`recolha.json`) já junta o que estava no projeto com o que registaste: põe-no em `data/recolha.json` no GitHub.

Cada troço é identificado pelos dois cruzamentos das pontas (ids do OpenStreetMap), por isso a recolha não se perde quando se volta a correr o `fetch_osm.py`. A largura medida decide se o passeio é «estreito» (menos de 120 cm). O número de troços confirmados aparece em **Sobre** e em **Camadas → Confirmados a pé**.

## Estrutura

```
graph.py              grafo, Dijkstra, A*, custos e tempos por perfil
server.py             servidor HTTP + API (/api/grafo, /api/rota, /api/encaixar, /api/reportes)
fetch_osm.py          descarrega ruas, escadas, paragens e locais do OpenStreetMap
static/index.html     interface (Leaflet)
static/motor.js       motor de rotas da versão online
data/                 osm.json (OpenStreetMap), recolha.json (confirmado a pé) e cacilhas.json (exemplo)
testes/paridade.py    garante que motor.js == graph.py
.github/workflows/    publicar o site (pages.yml) e atualizar os dados do OpenStreetMap (atualizar-dados.yml)
```

## Próximos passos

- [x] «Ver como a IA decide» e exemplo de um toque para a banca
- [x] Modo de recolha a pé e camada de troços confirmados
- [ ] Recolha a pé: largura dos passeios, rampas e estado do piso
- [ ] Calibrar as velocidades com cronómetro
- [x] Zona alargada a Almada centro e aviso quando a rota acessível mantém escadas
- [ ] Apresentação na AI Expo (16/12)

## Registo de uso de IA

Usámos um assistente de IA (**Claude, da Anthropic**) neste projeto, incluindo o código e a correção de erros. O Tiago definiu o que a ferramenta deve fazer, testou-a no browser e no telemóvel e reportou os erros que encontrou. A IA não é uma fonte: o que o assistente escreveu foi testado antes de ser usado.

| Data | Ferramenta | O que pedimos | O que usámos | O que alterámos |
|---|---|---|---|---|
| 10/11 | Claude | Primeira versão: grafo de Cacilhas, Dijkstra, perfis de mobilidade, interface com mapa | Código do motor (`graph.py`, `motor.js`) e da interface |Testámos a ferramenta e pedimos correções: o pin ficava ao lado da rua, os tempos davam menos que o Google Maps (6 min contra 9 min), e corrigimos classificações de paragens. A segurança foi revista por nós por ser matéria do curso (chave da API fora do código, verificação de certificado HTTPS). |
| 19/11 | Claude | Publicação no GitHub Pages e ligação ao domínio | Passos de configuração e o workflow `pages.yml` | Ativámos o GitHub Pages e apontar o domínio www.cacilhas-sem-degraus.eu. O workflow foi depois alterado para só publicar se o teste de paridade passar e para republicar quando os dados do OpenStreetMap são atualizados. |
| 27/11 | Claude | Pitch do projeto para a AI Expo | O PDF de 8 diapositivos | Alterámos o design e alguns pontos no PDF antes de enviar. |
| 30/11 | Claude | Melhorias depois do feedback do professor: «Ver como a IA decide», camada de troços confirmados a pé e modo de recolha | O código e os textos |Corrigimos o passo 4 da visita guiada para explicar a decisão sobre as escadas, e ajustámos o enquadramento do mapa porque a rota ficava tapada pelo painel. Os textos foram revistos por nós.|
| 02/12 | Claude | Alargar a zona a Almada centro (o Tiago escolheu Cacilhas + Almada centro) e corrigir diferenças entre o motor em Python e em JavaScript em mapas maiores | Alterações ao `fetch_osm.py`, `graph.py`, `motor.js` e ao teste de paridade | Foi escolhida a zona. |
| 02/12 | Claude | O Tiago viu uma rota acessível a passar por uma escada e perguntou porquê | Explicação (as muletas evitam as escadas mas não as proíbem) e um aviso novo no site | O problema foi detetado por nós numa captura de ecrã; o aviso foi proposto pela IA |
| 07/12 | Claude | README final e workflow que atualiza os dados no GitHub | O README e o `atualizar-dados.yml` | Corremos o workflow no GitHub, falhou à primeira por erro de rede, enviámos o erro e o script foi corrigido. Voltámos a correr e os dados foram atualizados. Pedimos o GIF e as capturas e organizámos o registo por membro. |


## Equipa

**Tiago Costa** · **André Filipe** · **Guilherme Lopes**

## Créditos

Dados © [contribuidores do OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL) · Altitudes: [Open Topo Data](https://www.opentopodata.org/) · Mapa: [Leaflet](https://leafletjs.com/), OpenStreetMap, Esri
