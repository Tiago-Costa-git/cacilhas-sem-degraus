# O que mudou nesta versão

## 1. Pin no sítio certo
- Antes: o clique saltava para o **cruzamento mais próximo** (um nó do grafo). Em ruas compridas o pin ficava até 60 m ao lado; e às vezes caía num pedaço de rua **isolado**, sem rota possível ("sem rota").
- Agora: o clique encaixa no **ponto mais próximo sobre a rua** (projeção na geometria do troço), só na **rede principal**. O troço é dividido em dois com um nó temporário, por isso a rota começa e acaba exatamente onde está o pin.
- Se o clique for longe de uma rua (ex.: dentro de um quarteirão), aparece uma linha tracejada até ao ponto da rua e o texto diz a que distância ficou. Mais de 80 m: o clique é recusado.
- Os pontos de interesse usam a posição real da paragem, também encaixada na rua.

## 2. Tempo de chegada
- Antes: minutos = distância / velocidade. Problemas:
  - "minutos a mais" comparava 1,4 m/s com 1,1 m/s: **na mesma rota dava +2 min** só pela velocidade diferente;
  - escadas contavam como plano; o elevador não tinha espera;
  - a rota começava num cruzamento e não no ponto clicado, por isso a distância estava errada.
- Agora: tempo troço a troço (ver README), mostrado em minutos inteiros; "minutos a mais" mede só o desvio, ao mesmo ritmo.

## 3. Segurança (curso de cibersegurança)
- A chave da CARTO saiu do código principal: fica em `static/config.js` (opcional, fora do ZIP e do GitHub). Sem ela, o site usa o mapa do OpenStreetMap, que não precisa de chave.
- `fetch_osm.py` já não desliga a verificação do certificado HTTPS (risco de man-in-the-middle); agora explica como instalar os certificados.
- O servidor só aceita ligações deste PC (127.0.0.1) e valida os parâmetros da rota.

## 4. Correções de dados
- "Terminal Rodoviário de Cacilhas" estava classificado como comboio → autocarro.
- Paragens do Metro Sul do Tejo passam a "metro"; "Cacilhas" barco e metro já não se fundem num só ponto.
- Removida a pasta `__pycache__`.

# Versão 3 (10/11)

- **Zoom até 21:** o mapa de fundo deixava de aparecer depois do zoom 19 (o OpenStreetMap só tem imagens até aí). Agora as imagens esticam nos zooms 20 e 21, por isso dá para ver as ruas mais de perto.
- **Perfis de mobilidade:** cadeira de rodas manual, cadeira elétrica, muletas/andarilho, carrinho de bebé e mobilidade reduzida, cada um com a sua velocidade e regras (ex.: muletas evitam escadas mas usam-nas se não houver alternativa; cadeira e carrinho nunca).
- **Reportar obstáculo:** botão no mapa → tocar na rua → escolher o tipo (carro no passeio, obras, buraco, falta de rampa…) e detalhes. Fica no mapa com um aviso e as rotas acessíveis passam a evitá-lo. "Já foi resolvido" remove-o.
  - Segurança: tipos fechados, texto limitado a 300 caracteres e mostrado sempre como texto (sem HTML, contra XSS), pedidos até 4 KB, máximo 500 reportes, escrita atómica do ficheiro.
- **Street View:** botões "Ver A/B no Street View" e "Ver este local" em cada troço e obstáculo (abre o Google Maps).
- **Interface nova:** mais simples, com escolha do perfil por ícones, cartões de tempo maiores, "trocar origem e destino", e a parte técnica (algoritmo e custos) recolhida em "Como funciona".
- Corrigido: carregar no botão de reportar disparava um clique no mapa por baixo dele.

# Versão 4 (10/11)

- **Tempos mais realistas:** a versão 3 dava 6 min 35 s de Cacilhas (metro) à Av. 25 de Abril; o Google Maps dá 9 min.
  Causas: velocidade de 1,4 m/s (ritmo em plano, sem paragens), nenhuma conta com a subida da Rua Cândido dos Reis
  nem com os cruzamentos. Agora: velocidades médias de cidade (a pé 1,25 m/s), atraso por cruzamento e declive
  (com altitudes, depois de correr o fetch_osm.py). Sem altitudes a mesma rota dá ~8 min; com a subida, ~9-10 min.
- **Mapa mais limpo:** fundo claro e sem cores (Stadia/CARTO, ou OpenStreetMap a cinzento); a rede, as escadas e as
  paragens ficam em camadas que se ligam no canto; nomes das paragens só ao passar o rato.
- **Pesquisa:** caixas de texto para origem e destino, com sugestões enquanto se escreve (ruas e paragens, sem
  acentos, setas e Enter). Escolher uma rua mostra-a no mapa; tocar ao longo dela afina o ponto. "Usar a minha
  localização" e "Trocar".
- **Percurso passo a passo:** lista das ruas da rota acessível, com metros e avisos (escadas, inclinação, obstáculo).
- `fetch_osm.py` inclui avenidas principais e altitudes.

# Versão 5 (10/11)

- **Estilo do mapa:** volta o estilo colorido de antes, mas mais limpo no modo "Simples". Botões para mudar para
  "Detalhado" (OpenStreetMap com lojas, cafés e números de porta) ou "Satélite".
- **Mostrar mais coisas, se quiser:** interruptor "Lojas e locais", com filtro por categoria (comer, saúde, lojas,
  serviços, lazer…). Os locais também aparecem na pesquisa. Precisa de voltar a correr o fetch_osm.py.
- **Interface "liquid glass":** mapa em ecrã inteiro com painéis de vidro fosco (desfoque e transparência),
  animações suaves: painel a entrar, rota a desenhar-se ao longo da rua, tempos a contar até ao valor final,
  pins a cair, passos a aparecer em sequência, interruptores e seletor animados. Quem tem "reduzir movimento"
  ativo no sistema vê tudo sem animações. No telemóvel o painel é uma folha em baixo e as camadas abrem num botão.

# Versão 7 (02/12)

- **Zona maior:** o mapa deixa de cobrir só Cacilhas e passa a cobrir também o Ginjal, Almada Velha e o centro de
  Almada até à Praça S. João Baptista (cerca de 2,1 km x 2,1 km, quatro vezes a área anterior). Os limites estão no
  topo do `fetch_osm.py` (variável `BBOX`). É preciso correr `python3 fetch_osm.py` para descarregar a zona nova.
- **Dados mais limpos:** ficam de fora os corredores de parques de estacionamento, as entradas de garagem e os
  caminhos privados. As formas das ruas são gravadas com 5 casas decimais (cerca de 1 m), para o ficheiro ficar leve.
- **Download mais robusto:** se o servidor do Overpass estiver ocupado, o script tenta um segundo servidor; as
  altitudes voltam a ser pedidas se o serviço disser que houve demasiados pedidos.
- **Python e JavaScript iguais em mapas grandes:** com redes maiores, os dois motores davam por vezes resultados
  diferentes no último arredondamento (ex.: subida de 18 m num e 19 m no outro). Causas e correções:
  o `sum()` do Python 3.12+ soma com mais precisão do que o JavaScript (passou a usar uma soma simples igual);
  a conversão para radianos fazia as contas por outra ordem; o arredondamento a uma casa decimal tratava os
  empates exatos (ex.: 2272,25) de forma diferente. O teste de paridade passou em 5 redes de teste com 3 000 cruzamentos.
- **Visita guiada mais rápida:** a animação dos cruzamentos visitados demora no máximo uns 4 segundos, mesmo
  quando o algoritmo visita milhares de cruzamentos; o mapa enquadra a rota sem ficar por baixo do painel de camadas.
- **Aviso quando a rota tem escadas:** com os perfis Muletas e Mobilidade reduzida, as escadas são evitadas mas
  não proibidas (custam 6 e 4 vezes mais). Antes, quando a rota mantinha escadas, o site dizia apenas que «as duas
  rotas coincidem». Agora avisa, mostra quanto mais longo seria o caminho sem nenhuma escada (ou diz que não existe)
  e sugere os perfis Cadeira ou Carrinho, que as proíbem. A visita guiada explica a mesma decisão no passo 4.

# Versão 8 (07/12, entrega final de FIA)

- **README completo** para a entrega: experimentar em 2 minutos, que modelo usa (Dijkstra e A*), com que dados (e que não
  há treino), limitações, como pôr a correr só com o README e registo de uso de IA.
- **Novo workflow «Atualizar dados do OpenStreetMap»** (`.github/workflows/atualizar-dados.yml`): descarrega a zona nova
  no próprio GitHub (Actions > Run workflow), verifica os dados, corre o teste de paridade e só então guarda
  `data/osm.json`. Depois o site publica-se sozinho. Se faltarem ruas ou altitudes, falha e deixa os dados antigos.
- **`fetch_osm.py` mais robusto (07/12):** no GitHub, o primeiro servidor do Overpass dava «Network is unreachable» (endereço IPv6
  sem rota; o script passa a pedir só IPv4) e o segundo respondia com uma página que não era JSON (o script rebentava em vez de
  passar ao seguinte). Agora tenta 4 servidores, aceita respostas inválidas como falha, espera e repete até 3 voltas, e mostra o
  início da resposta quando não é JSON.

### 07/12 (tarde de entrega)
- O botão **▶ Exemplo** mostrava um percurso de 113 m em que as duas rotas coincidiam: os nomes dos pontos que ele procurava já não existiam nos dados novos e o código caía no primeiro e no último ponto da lista. Passou a usar um percurso real com escadas: Rua Capitão Leitão (Almada) até ao cais de Cacilhas (603 m com escadas contra 1048 m sem escadas). Se os nomes mudarem outra vez, continua a haver o recurso anterior.
- README com GIF de demonstração e capturas (`docs/`), geradas a partir do próprio site com os dados reais.
