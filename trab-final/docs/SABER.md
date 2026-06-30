# SABER.md - Guia para apresentar o trabalho

Este arquivo e material de estudo. Ele nao precisa ser entregue. A ideia e
voce conseguir explicar o trabalho mesmo se a pergunta vier do zero:
o que cada etapa faz, por que ela existe, qual conceito de PDI esta por tras
e quais sao as limitacoes honestas do metodo.

Base principal usada aqui:

- `docs/relatorio.tex`: texto final do relatorio.
- `src/pipeline.py`: implementacao real do pipeline.
- `src/ajustes.py`: parametros reais usados no codigo.
- Slides `PDI_03 - Histogramas`: histograma, equalizacao e HSV.
- Slides `PDI_05 - Filtragem Espacial`: filtros, vizinhanca e Gaussiano.
- Slides `PDI_09 - Processamento Morfologico`: erosao, dilatacao, abertura,
  fechamento e componentes conexos.
- Slides `PDI_10 - Segmentacao`: segmentacao, bordas, Canny, limiarizacao e
  Otsu.
- Slides `PDI_11 - Representacao e Descricao`: contornos, fronteiras e
  descritores de forma.

## Ideia geral do trabalho

O trabalho e um pipeline de ALPR, ou Automatic License Plate Recognition.
O sistema recebe uma imagem de veiculo e tenta produzir a string da placa.

O fluxo e:

1. ler imagem, anotacao da caixa real e gabarito da placa;
2. redimensionar a imagem para uma escala mais estavel;
3. pre-processar a imagem para facilitar deteccao de bordas;
4. detectar uma regiao candidata a placa;
5. voltar a caixa para a escala original e recortar a ROI;
6. classificar o tipo da placa como Antiga, Mercosul ou Indefinida;
7. segmentar possiveis caracteres dentro da ROI;
8. chamar OCR com Tesseract;
9. calcular metricas de ROI, tipo, caracteres e placa completa;
10. salvar tabelas e imagens de conferencia.

A parte principal do trabalho e PDI classico. O Tesseract entra so no final,
depois que o codigo ja tentou encontrar e preparar a ROI da placa.

Uma frase boa para abrir a apresentacao:

> O objetivo foi montar um pipeline explicavel de PDI classico para placas:
> primeiro eu transformo a imagem em uma representacao mais facil de analisar,
> depois procuro uma regiao com caracteristicas de placa, separo os caracteres
> e so entao uso OCR para transformar imagem em texto.

## O que o professor queria no enunciado

O enunciado pede que a deteccao da placa seja feita com tecnicas classicas de
PDI, nao com rede neural. Tambem pede justificativa de cada etapa com conceitos
como filtros, histogramas, morfologia, segmentacao e conectividade.

Por isso a arquitetura do projeto foi mantida simples e explicavel:

- pre-processamento com cinza, equalizacao e Gaussiano;
- deteccao com Canny, fechamento morfologico, contornos e filtros geometricos;
- classificacao por cor em HSV;
- segmentacao de caracteres por Otsu e componentes conexos;
- OCR apenas depois da ROI processada;
- avaliacao com IoU, acuracia por caractere e acuracia de placa completa.

## Conceito central: segmentacao

Segmentar e dividir a imagem em partes que fazem sentido para a aplicacao.
No nosso caso, a parte mais importante e a placa. Depois, dentro da placa,
as partes importantes sao os caracteres.

Os slides de segmentacao separam as abordagens classicas em dois grupos:

- descontinuidades: procurar mudancas bruscas de intensidade, como bordas;
- similaridades: agrupar pixels parecidos, como na limiarizacao.

O trabalho usa os dois:

- para achar a placa, usa descontinuidades, porque a placa e os caracteres
  geram muitas bordas;
- para separar caracteres, usa similaridade, porque depois da ROI a ideia e
  separar pixels claros e escuros por limiarizacao.

Essa e uma justificativa forte:

> Eu uso bordas para localizar a placa porque a placa e uma estrutura
> retangular com varias descontinuidades internas. Depois que a ROI esta
> recortada, eu uso limiarizacao e componentes conexos porque o problema vira
> separar objetos de texto do fundo da placa.

## Como a ideia vira codigo

A ideia mais importante: o trabalho nao e uma chamada direta ao OCR. O OCR e a ultima etapa. Antes dele, o codigo tenta transformar uma foto comum em uma ROI de placa mais limpa e mais explicavel.

No `src/main.py`, a execucao passa por cada linha do CSV e chama o pipeline:

```python
resultado = processar_imagem(
    caminho=caminho,
    caixa_real=caixa_real,
    placa_real=linha["placa"],
    salvar_etapas=salvar_etapas,
)
resultado["grupo"] = grupo_da_imagem(linha["image_path"])
resultado["tipo_real"] = tipo_real_da_placa(linha["placa"])
resultado["acerto_tipo"] = resultado["tipo"] == resultado["tipo_real"]
```

Por que isso foi feito assim:

- `main.py` cuida de entrada, saida, tabela e metricas globais;
- `pipeline.py` cuida da imagem em si;
- isso deixa claro o que e processamento de imagem e o que e avaliacao;
- tambem evita misturar codigo de experimento com codigo de PDI.

A funcao central e `processar_imagem`. Ela e o resumo real do trabalho:

```python
original = abrir_imagem(caminho)
imagem, escala_x, escala_y = _redimensionar(original)
pre_processada = pre_processar(imagem)
caixa_menor, roi_menor = detectar_placa(imagem, pre_processada)
caixa_prevista = _voltar_caixa_original(caixa_menor, escala_x, escala_y)

if caixa_prevista:
    x, y, w, h = caixa_prevista
    roi = original[y : y + h, x : x + w]
else:
    roi = roi_menor

tipo = classificar_tipo_placa(roi)
caracteres, rotulos = segmentar_caracteres(roi)
placa_prevista = reconhecer_placa(roi, caracteres)
metricas = avaliar_resultado(caixa_prevista, caixa_real, placa_prevista, placa_real)
```

Como explicar essa funcao:

> Primeiro eu abro a imagem, reduzo para uma escala padrao e faco o pre-processamento. Depois detecto uma caixa candidata na imagem menor, volto essa caixa para a escala original e recorto a ROI original para preservar detalhe. So depois disso classifico o tipo, segmento caracteres, chamo OCR e calculo metricas.

O ponto forte dessa estrutura e que cada etapa recebe uma entrada mais especifica que a anterior:

```text
foto inteira -> imagem pre-processada -> caixa candidata -> ROI da placa -> caracteres/texto -> metricas
```

Isso e exatamente a ideia de uma pipeline: cada passo reduz o problema para o proximo.

## Dataset e anotacoes

O dataset tem 31 placas-base e 62 imagens no total:

- 31 imagens originais;
- 31 versoes recortadas, chamadas no projeto de `roubada`.

Cada imagem tem:

- uma caixa manual em `inputs/anotacoes.csv`, no formato `image_path,x,y,w,h`;
- o texto correto da placa em `inputs/gabarito.csv`.

A caixa manual e necessaria para calcular IoU. Sem ela, daria para olhar a
imagem visualmente, mas nao daria para medir automaticamente se a ROI prevista
esta certa.

A versao recortada existe para comparar o comportamento do algoritmo quando
ha menos informacao ao redor da placa. Isso ajuda a enxergar se o problema esta
mais na busca da placa na cena inteira ou na leitura da placa depois que ela
esta mais proxima.

## Redimensionamento para 900 pixels

Antes de detectar a placa, imagens largas sao reduzidas para
`LARGURA_PROCESSAMENTO = 900`, mantendo a proporcao.

Justificativa:

- deixa a execucao mais rapida;
- deixa filtros e contornos operarem em uma escala mais parecida entre imagens;
- evita que uma foto muito grande gere milhares de bordas pequenas demais;
- depois a caixa detectada volta para a escala original, entao a avaliacao
  continua comparavel com a anotacao manual.

O ponto importante e: a deteccao roda numa imagem menor, mas o OCR usa a ROI
recortada da imagem original, para preservar detalhe.

Frase pronta:

> Eu detecto em escala reduzida para estabilizar e acelerar a busca da placa,
> mas volto a caixa para a imagem original antes do OCR para nao jogar fora
> detalhe dos caracteres.

## Pre-processamento

No codigo, `pre_processar(imagem)` faz:

1. conversao para tons de cinza;
2. equalizacao de histograma;
3. filtro Gaussiano 5x5.

### Por que converter para cinza

O Canny trabalha com intensidade. Para detectar bordas, o que importa primeiro
e a mudanca de claro para escuro, nao a cor exata do pixel.

A imagem colorida BGR tem tres canais. Converter para cinza simplifica o
problema para uma matriz de intensidades. Isso combina com os conceitos dos
slides de histograma e segmentacao, que trabalham muito com niveis de cinza.

### Por que equalizar histograma

O histograma mostra quantos pixels existem em cada nivel de cinza. Pelos slides,
ele da indicios de brilho e contraste. A equalizacao redistribui os niveis de
cinza para aumentar o intervalo dinamico e melhorar o contraste.

No trabalho, isso ajuda porque fotos de rua e internet tem iluminacoes muito
diferentes. Uma placa pode estar em sombra, reflexo ou baixa exposicao. Ao
equalizar, o codigo tenta deixar as diferencas de intensidade mais evidentes
antes de procurar bordas.

Frase pronta:

> A equalizacao entra como realce de contraste. Ela nao entende placa, mas
> melhora a distribuicao dos tons de cinza para que bordas e caracteres fiquem
> mais destacaveis para as etapas seguintes.

### Por que filtro Gaussiano

O filtro Gaussiano e um filtro espacial de suavizacao. Ele substitui cada pixel
por uma media ponderada da vizinhanca, dando mais peso aos pixels proximos do
centro. Pelos slides de filtragem, suavizacao reduz ruido, mas tambem pode
borrar um pouco a imagem.

Isso e importante antes do Canny porque detectores de borda respondem a
mudancas bruscas de intensidade. Ruido tambem e mudanca brusca. Se nao suavizar,
o algoritmo pode detectar bordas falsas.

O codigo usa kernel 5x5 no pre-processamento geral e 3x3 em algumas etapas da
ROI. O 5x5 suaviza a imagem inteira antes da deteccao; o 3x3 e mais leve para
nao destruir detalhes dos caracteres.

Frase pronta:

> O Gaussiano reduz ruido antes da borda. A troca e que ele borra um pouco,
> entao o kernel nao pode ser grande demais.

## Deteccao da placa

A funcao `detectar_placa(imagem, pre_processada)` segue esta ordem:

1. Canny para detectar bordas;
2. fechamento morfologico para juntar bordas proximas;
3. contornos externos para gerar regioes candidatas;
4. filtros de proporcao e area;
5. pontuacao dos candidatos por densidade de bordas, proporcao, area e
   componentes parecidos com texto.

Essa etapa usa principalmente segmentacao por descontinuidade.

### Deteccao sem pular etapas

Se essa parte estiver confusa, pense assim: o algoritmo nao sabe o que e uma placa. Ele so consegue manipular matrizes de pixels. Entao a deteccao e uma sequencia de transformacoes para chegar em uma hipotese de caixa.

Fluxo mental:

```text
imagem colorida
-> imagem em cinza realcada e suavizada
-> mapa de bordas
-> bordas conectadas pela morfologia
-> contornos
-> caixas candidatas
-> caixas filtradas por forma e area
-> caixa com maior pontuacao
-> ROI da placa
```

O ponto chave: a placa nao aparece magicamente. Ela e escolhida como a melhor caixa entre varios candidatos.

### O que existe em cada etapa

Antes do Canny, a imagem e uma matriz de intensidades. Cada pixel tem um valor de cinza.

Depois do Canny, a imagem vira quase um desenho de linhas:

```text
pixel branco = aqui provavelmente tem borda
pixel preto  = aqui provavelmente nao tem borda
```

Depois do fechamento morfologico, linhas proximas ficam mais conectadas. Isso e importante porque `findContours` trabalha melhor quando os objetos estao mais inteiros.

Depois do `findContours`, o codigo deixa de pensar pixel por pixel e passa a pensar em objetos:

```python
contornos, _ = cv2.findContours(fechada, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
```

Cada contorno e uma fronteira. Como fronteira irregular e dificil de comparar, o codigo resume cada contorno com uma caixa:

```python
x, y, w, h = cv2.boundingRect(contorno)
```

Essa caixa e so uma hipotese. Ela ainda nao e placa.

### Por que nao basta pegar o maior contorno

Se pegasse o maior contorno, o algoritmo poderia escolher:

- para-choque;
- grade frontal;
- farol;
- uma sombra;
- a lateral do carro;
- um retangulo do fundo.

Por isso a deteccao tem duas fases depois dos contornos:

1. descartar candidatos claramente ruins;
2. pontuar os candidatos restantes.

Descartar candidatos ruins:

```python
proporcao = w / h
area_relativa = (w * h) / area_img
if not (ajustes.PROPORCAO_MIN <= proporcao <= ajustes.PROPORCAO_MAX):
    continue
if not (ajustes.AREA_MIN <= area_relativa <= ajustes.AREA_MAX):
    continue
```

Aqui, `continue` significa: "essa caixa nao parece placa, pula para o proximo contorno".

A placa brasileira e larga, entao `w / h` precisa estar em uma faixa plausivel. A caixa tambem nao pode ser pequena demais nem grande demais em relacao a imagem.

### O que significa `area_relativa`

O codigo nao usa area em pixels absolutos porque as imagens podem ter tamanhos diferentes.

```python
area_relativa = (w * h) / area_img
```

Isso significa:

```text
quanto da imagem essa caixa ocupa?
```

Exemplo mental:

- `0.01` = 1% da imagem;
- `0.55` = 55% da imagem.

Por que isso ajuda:

- uma placa nao deve ser um pontinho minusculo;
- nas imagens recortadas, a placa pode ocupar bastante da imagem;
- por isso o limite superior e alto.

### O que significa `densidade` de bordas

Trecho:

```python
roi_bordas = bordas[y : y + h, x : x + w]
densidade = cv2.countNonZero(roi_bordas) / max(1, w * h)
```

`roi_bordas` e o pedaco do mapa de bordas dentro da caixa candidata. O fatiamento `y : y + h` pega as linhas verticais da caixa, e `x : x + w` pega as colunas horizontais da caixa.
`countNonZero` conta quantos pixels brancos existem ali.

Entao `densidade` significa:

```text
qual porcentagem da caixa contem bordas?
```

Por que isso importa:

- placa tem borda externa;
- letras e numeros geram varias bordas internas;
- regioes lisas do carro tendem a ter menos bordas internas.

Mas densidade sozinha nao resolve. Uma grade do carro tambem pode ter muitas bordas. Por isso ela e apenas um termo da pontuacao.

### O que significa `distancia_proporcao`

Trecho:

```python
distancia_proporcao = abs(proporcao - ajustes.PROPORCAO_IDEAL)
```

Se a proporcao da caixa esta perto de `3.07`, a distancia e pequena. Se esta longe, a distancia cresce.

Na pontuacao:

```python
- distancia_proporcao * 0.05
```

Ou seja: quanto mais longe do formato esperado, mais pontos perde.

Importante: o codigo nao exige proporcao exatamente 3.07. Ele so favorece candidatos proximos disso. Essa diferenca e essencial para explicar:

> Eu uso 3.07 como referencia de pontuacao, nao como filtro rigido, porque a placa pode estar em perspectiva ou a caixa pode pegar sobra.

### O que significa contar componentes parecidos com texto

Dentro de cada candidata, o codigo chama:

```python
componentes = _contar_componentes_texto(imagem[y : y + h, x : x + w])
```

Essa funcao tenta responder:

```text
dentro dessa caixa existem manchas com tamanho parecido com letra/numero?
```

Ela nao esta lendo a placa. Ela so esta contando sinais de texto.

Por que isso ajuda:

- uma placa deve ter caracteres;
- o numero esperado e proximo de 7;
- um retangulo vazio pode ter forma de placa, mas nao tem texto;
- uma grade pode ter bordas, mas nao necessariamente componentes com forma de caractere.

### Como a pontuacao decide

Trecho completo:

```python
pontos = (
    densidade * 2
    + area_relativa * 5
    - distancia_proporcao * 0.05
    + min(componentes, 8) * ajustes.PESO_COMPONENTES
    - distancia_componentes * ajustes.PENALIDADE_COMPONENTES
)
```

Leia assim:

```text
pontos aumentam se:
- a caixa tem muitas bordas;
- a area e plausivel;
- tem componentes parecidos com caracteres.

pontos diminuem se:
- a proporcao foge do formato de placa;
- a quantidade de componentes fica longe de 7.
```

O codigo guarda a melhor candidata:

```python
if pontos > melhor_pontos:
    melhor_pontos = pontos
    melhor_caixa = (x, y, w, h)
```

No fim, se achou uma melhor caixa, ela vira ROI:

```python
x, y, w, h = melhor_caixa
return melhor_caixa, imagem[y : y + h, x : x + w]
```

Essa linha e importante: `imagem[y : y + h, x : x + w]` e o recorte da placa candidata.

### Mapa das variaveis da deteccao

Se voce se perder no codigo, leia as variaveis assim:

| Variavel         | O que e                                    | Para que serve                                              |
| ---------------- | ------------------------------------------ | ----------------------------------------------------------- |
| `pre_processada` | imagem em cinza, equalizada e suavizada    | entrada limpa para o Canny                                  |
| `bordas`         | imagem binaria de bordas                   | marcar descontinuidades da cena                             |
| `kernel`         | elemento estruturante 5x2                  | definir como a morfologia conecta bordas                    |
| `fechada`        | mapa de bordas depois do fechamento        | juntar quebras pequenas e formar regioes mais continuas     |
| `contornos`      | lista de fronteiras encontradas            | gerar candidatos a objetos                                  |
| `x, y, w, h`     | caixa em volta de um contorno              | transformar uma fronteira irregular em retangulo comparavel |
| `proporcao`      | `w / h`                                    | medir se a caixa e larga como placa                         |
| `area_relativa`  | area da caixa dividida pela area da imagem | medir se a caixa tem tamanho plausivel                      |
| `roi_bordas`     | pedaco de `bordas` dentro da caixa         | medir quantas bordas existem na candidata                   |
| `densidade`      | porcentagem de bordas dentro da caixa      | favorecer regioes com textura de placa/texto                |
| `componentes`    | manchas parecidas com caracteres           | verificar se existe sinal interno de texto                  |
| `pontos`         | nota final da candidata                    | comparar uma caixa contra outra                             |
| `melhor_caixa`   | caixa com maior nota ate agora             | guardar a hipotese final de placa                           |

A ordem da deteccao em uma frase:

> `bordas` mostra onde ha descontinuidades; `fechada` junta essas bordas; `contornos` transforma regioes em candidatos; `boundingRect` transforma candidatos em caixas; os filtros removem caixas ruins; a pontuacao escolhe a melhor caixa.

### Linha por linha mental da funcao `detectar_placa`

```python
bordas = cv2.Canny(pre_processada, ajustes.CANNY_BAIXO, ajustes.CANNY_ALTO)
```

Aqui eu saio da imagem em cinza e entro em uma imagem de bordas. Isso e segmentacao por descontinuidade: procuro mudancas bruscas de intensidade.

```python
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 2))
fechada = cv2.morphologyEx(bordas, cv2.MORPH_CLOSE, kernel, iterations=1)
```

Aqui eu digo para a morfologia: conecte falhas pequenas principalmente na horizontal. O kernel 5x2 tem esse formato porque placa e texto sao estruturas horizontais.

```python
contornos, _ = cv2.findContours(fechada, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
```

Aqui eu transformo a imagem binaria em uma lista de objetos. `RETR_EXTERNAL` pega contornos externos, porque eu quero regioes candidatas, nao todos os detalhes internos.

```python
for contorno in sorted(contornos, key=cv2.contourArea, reverse=True)[:40]:
```

Aqui eu olho primeiro os maiores contornos e limito a 40 para evitar gastar tempo com muitos detalhes pequenos. Isso nao significa escolher o maior; significa testar candidatos maiores primeiro.

```python
x, y, w, h = cv2.boundingRect(contorno)
```

Aqui cada contorno vira uma caixa retangular. Mesmo que o contorno seja irregular, a caixa permite calcular proporcao, area e recortar a ROI.

```python
if not (ajustes.PROPORCAO_MIN <= proporcao <= ajustes.PROPORCAO_MAX):
    continue
```

Aqui eu descarto caixas com formato pouco plausivel. `continue` e importante: ele nao para a funcao; ele ignora essa candidata e passa para a proxima.

```python
if pontos > melhor_pontos:
    melhor_pontos = pontos
    melhor_caixa = (x, y, w, h)
```

Aqui eu mantenho a melhor hipotese ate agora. No final, `melhor_caixa` e a candidata vencedora.

### O que a deteccao NAO faz

Isso ajuda a evitar explicacao errada:

- ela nao le letras;
- ela nao sabe o texto da placa;
- ela nao usa o gabarito;
- ela nao usa OCR;
- ela nao prova que a caixa e placa, apenas escolhe a candidata mais plausivel;
- ela nao usa IA ou treinamento.

O gabarito so entra depois, na avaliacao. Durante a deteccao, o algoritmo trabalha apenas com pixels e heuristicas de PDI.

### Onde entram os conceitos dos slides na deteccao

| Conceito dos slides         | Onde aparece no codigo                  | Por que entra                                |
| --------------------------- | --------------------------------------- | -------------------------------------------- |
| Histograma/equalizacao      | `cv2.equalizeHist`                      | realcar contraste antes das bordas           |
| Filtro espacial             | `cv2.GaussianBlur`                      | reduzir ruido antes do Canny                 |
| Segmentacao por bordas      | `cv2.Canny`                             | achar descontinuidades da placa e caracteres |
| Morfologia                  | `cv2.morphologyEx(... MORPH_CLOSE ...)` | juntar bordas quebradas                      |
| Representacao por fronteira | `cv2.findContours`                      | transformar pixels em objetos candidatos     |
| Descritores de forma        | `w / h`, area relativa                  | avaliar se a caixa parece placa              |
| Componentes conexos         | `_contar_componentes_texto`             | estimar presenca de texto interno            |

### Resposta curta se perguntarem "como voce detecta a placa?"

> Eu nao detecto a placa por OCR. Primeiro transformo a imagem em bordas com Canny. Depois uso fechamento morfologico para conectar bordas proximas. Em seguida extraio contornos, transformo cada contorno em uma caixa e descarto caixas com proporcao ou area pouco plausiveis. Das caixas restantes, escolho a que combina melhor densidade de bordas, formato de placa e sinais de texto interno.

### Resposta se perguntarem "por que sua deteccao erra?"

> Porque esse metodo classico trabalha com heuristicas visuais. Se outro objeto tiver bordas, proporcao e textura parecidas com placa, ele pode competir com a placa verdadeira. E se a placa estiver borrada, inclinada, com reflexo ou pequena demais, os sinais usados pela pontuacao ficam fracos.

### Por que Canny

Uma borda e a fronteira entre regioes com niveis de cinza diferentes. Placas
tem varias bordas:

- a borda externa do retangulo;
- transicoes entre fundo da placa e caracteres;
- bordas internas dos caracteres.

O Canny e adequado porque, segundo os slides, ele tenta ter:

- baixa taxa de erros;
- boa localizacao da borda;
- resposta mais fina, evitando bordas muito grossas;
- conexao de bordas por dupla limiarizacao com histerese.

Resumo do Canny:

1. suaviza a imagem, normalmente com Gaussiano;
2. calcula gradiente em x e y;
3. calcula magnitude e direcao do gradiente;
4. aplica supressao de nao maximos para afinar a borda;
5. usa dois limiares: borda forte e borda fraca conectada a borda forte.

No projeto:

- `CANNY_BAIXO = 110`;
- `CANNY_ALTO = 260`.

O limiar alto pega bordas fortes. O limiar baixo permite manter bordas mais
fracas quando elas estao conectadas a uma borda forte. Isso e a ideia da
histerese.

Se os limiares forem baixos demais, entra muito ruido. Se forem altos demais,
bordas fracas da placa somem. Esses valores foram escolhidos por teste pratico
no dataset.

Frase pronta:

> Eu escolhi Canny porque a placa e uma estrutura rica em bordas. O Canny nao
> da a placa diretamente; ele entrega um mapa de bordas que eu ainda preciso
> organizar com morfologia e contornos.

### Por que fechamento morfologico

Morfologia matematica estuda a forma dos objetos na imagem usando um elemento
estruturante. Pelos slides, as operacoes basicas sao:

- dilatacao: expande regioes, conecta partes proximas e preenche pequenas
  lacunas;
- erosao: desgasta regioes, remove detalhes pequenos e separa partes finas;
- abertura: erosao seguida de dilatacao, boa para remover ruido pequeno;
- fechamento: dilatacao seguida de erosao, boa para fechar lacunas e unir
  descontinuidades estreitas.

Depois do Canny, as bordas podem ficar quebradas. Uma placa pode aparecer como
varios pedacos de linha: contorno externo, letras, reflexos, parafusos etc.
O fechamento ajuda a juntar essas partes em regioes mais continuas.

No projeto:

- `KERNEL_LARGURA = 5`;
- `KERNEL_ALTURA = 2`;
- `MORFOLOGIA_ITERACOES = 1`.

O kernel 5x2 e retangular e mais largo que alto. Isso foi escolhido porque uma
placa e mais larga do que alta e os caracteres ficam alinhados na horizontal.
Entao faz sentido juntar mais no sentido horizontal do que vertical.

Usar uma iteracao so evita grudar regioes demais. Se aplicar fechamento varias
vezes, o risco e juntar para-choque, grade, farol ou fundo com a placa.

Frase pronta:

> Depois do Canny eu tenho bordas quebradas. O fechamento 5x2 junta pequenas
> falhas horizontais, que e o padrao esperado de placa e caracteres, sem
> tentar fundir a imagem inteira.

### Por que contornos

Depois da morfologia, `cv2.findContours` extrai fronteiras das regioes brancas
da imagem binaria. Isso transforma pixels soltos em objetos candidatos.

Pelos slides de representacao e descricao, depois da segmentacao e comum
transformar os pixels binarios em uma representacao mais compacta, como
fronteira/contorno, e depois calcular propriedades geometricas.

No codigo, cada contorno vira uma caixa delimitadora com `cv2.boundingRect`.
Essa caixa tem `x, y, w, h`. A partir dela o algoritmo calcula:

- proporcao `w / h`;
- area relativa `(w * h) / area_img`;
- densidade de bordas dentro da caixa;
- quantidade de componentes parecidos com letras/numeros.

### Por que filtrar por proporcao

Placas brasileiras sao retangulares e mais largas do que altas. Por isso o
codigo descarta caixas muito quadradas ou estreitas.

Parametros reais:

- `PROPORCAO_MIN = 1.6`;
- `PROPORCAO_MAX = 6.0`;
- `PROPORCAO_IDEAL = 3.07`.

A proporcao ideal nao e uma lei fixa. Ela e uma referencia para pontuar melhor
candidatos parecidos com placa. O intervalo e mais largo porque a placa pode
estar inclinada, em perspectiva, parcialmente recortada ou detectada com sobra.

Frase pronta:

> A proporcao e um descritor geometrico simples. Eu nao espero que toda caixa
> tenha exatamente a proporcao real da placa, porque ha perspectiva e erro de
> deteccao, mas caixas muito fora desse intervalo deixam de ser plausiveis.

### Por que filtrar por area

Parametros reais:

- `AREA_MIN = 0.01`;
- `AREA_MAX = 0.55`.

Area pequena demais costuma ser ruido, letra isolada ou detalhe do carro.
Area grande demais costuma ser uma regiao inteira da cena. O limite superior e
alto porque as imagens `roubada` sao recortadas e a placa pode ocupar grande
parte da imagem.

### Como a pontuacao escolhe a melhor placa

O codigo nao pega simplesmente o maior contorno. Ele pontua cada candidato:

- mais densidade de bordas ajuda;
- area relativa ajuda um pouco;
- distancia da proporcao ideal tira pontos;
- quantidade de componentes de texto ajuda;
- distancia de 7 componentes tira pontos.

O numero 7 aparece porque placas brasileiras tem 7 caracteres.

Parametros reais:

- `COMPONENTES_ESPERADOS = 7`;
- `PESO_COMPONENTES = 0.3`;
- `PENALIDADE_COMPONENTES = 0.2`.

Isso e importante para a justificativa: uma placa nao e so um retangulo. Ela e
um retangulo com conteudo textual. A pontuacao tenta juntar forma e textura.

Frase pronta:

> A caixa candidata precisa parecer placa por fora e por dentro: por fora,
> formato retangular; por dentro, varias bordas e componentes parecidos com
> caracteres.

## Por que a deteccao alternativa com Otsu nao ficou

Foi testada uma deteccao alternativa por limiarizacao/Otsu e componentes de
texto, mas ela ficou pior para achar a ROI. Isso faz sentido conceitualmente.

Otsu e bom quando o histograma tem duas classes relativamente separaveis, por
exemplo caracteres escuros e fundo claro dentro de uma ROI de placa. Na imagem
inteira, o cenario tem carro, rua, sombra, farol, vidro, reflexo, predio etc.
O histograma global nao representa apenas "placa vs fundo".

Por isso, Otsu foi mantido onde ele e mais forte: depois que a ROI ja foi
recortada, para separar caracteres do fundo da placa.

Frase pronta:

> Otsu e uma boa ferramenta, mas no lugar certo. Na imagem inteira, o problema
> nao e claramente bimodal. Dentro da ROI da placa, a separacao entre texto e
> fundo fica muito mais parecida com o caso que Otsu resolve bem.

## Classificacao Antiga vs Mercosul

A funcao `classificar_tipo_placa(roi_colorida)` usa uma regra de cor.

Passos:

1. pega os 25% superiores da ROI;
2. converte essa faixa para HSV;
3. cria uma mascara para azul;
4. calcula a proporcao de pixels azuis;
5. se passar de 5%, classifica como Mercosul;
6. caso contrario, classifica como Antiga.

Parametros reais:

- faixa superior: `altura * 0.25`;
- azul em HSV: H entre 90 e 135, S acima de 40, V acima de 40;
- proporcao minima azul: `0.05`.

### Por que HSV

No BGR, cor e brilho ficam misturados. No HSV:

- H (Hue / Matiz) representa a cor;
- S (Saturation / Saturacao) representa o quanto a cor e viva;
- V (Value / Valor) representa o brilho.

Isso facilita procurar azul, porque da para filtrar por matiz e ainda exigir
minimo de saturacao e brilho.

### Por que olhar o topo

A placa Mercosul tem faixa azul na parte superior. A placa antiga nao tem essa
faixa. Entao nao e necessario analisar a ROI inteira; olhar o topo reduz ruido
de caracteres e fundo.

Limitacao honesta:

- se a ROI estiver errada, a classificacao tambem erra;
- reflexo, sombra ou baixa saturacao podem esconder o azul;
- objetos azuis acima ou perto da placa podem gerar falso Mercosul.

Frase pronta:

> Essa etapa usa uma caracteristica visual especifica do layout Mercosul: a
> faixa azul no topo. Por isso HSV e melhor que BGR, porque separa melhor tom,
> saturacao e brilho.

## Segmentacao de caracteres

A funcao `segmentar_caracteres(roi_colorida)` faz:

1. converte a ROI para cinza;
2. aplica Gaussiano 3x3;
3. binariza com Otsu invertido;
4. aplica abertura morfologica 2x2;
5. extrai componentes conexos com conectividade 8;
6. filtra componentes por altura, largura e area;
7. ordena os candidatos da esquerda para a direita;
8. cria uma imagem colorida de visualizacao.

Aqui o problema ja e menor: em vez de achar placa na imagem toda, o codigo tenta
separar caracteres dentro de uma ROI.

## Limiarizacao

Limiarizacao, ou thresholding, transforma uma imagem em duas classes. Um pixel
fica em uma classe se sua intensidade for menor ou igual ao limiar `T`; caso
contrario, fica na outra.

Em termos simples:

```text
se intensidade <= T: pixel vira 0
se intensidade >  T: pixel vira 255
```

Isso e segmentacao por similaridade: pixels parecidos em intensidade sao
agrupados na mesma classe.

O problema e escolher `T`. Se `T` for ruim, o fundo entra como caractere ou o
caractere desaparece.

## Otsu em detalhe

O metodo de Otsu escolhe automaticamente um limiar global usando o histograma
da imagem.

Ideia intuitiva:

> Otsu testa varios limiares possiveis e escolhe aquele que separa melhor duas
> classes de pixels.

Nos slides, Otsu e chamado de limiarizacao global otima porque maximiza a
variancia entre classes. Isso quer dizer: ele procura um `T` que deixe as duas
classes o mais distintas possivel em termos de intensidade.

### Passo mental do Otsu

Imagine uma imagem em cinza com intensidades de 0 a 255.

Para cada possivel limiar `T`, o metodo separa o histograma em:

- classe C0: pixels com intensidades de 0 ate T;
- classe C1: pixels com intensidades de T+1 ate 255.

Para cada divisao, ele calcula:

- a probabilidade de cada classe, isto e, quanto da imagem caiu em C0 e C1;
- a media de intensidade de C0;
- a media de intensidade de C1;
- a media global da imagem;
- a variancia entre classes.

A variancia entre classes cresce quando:

- as duas classes tem medias bem separadas;
- as duas classes tem peso relevante na imagem.

O melhor `T` e o que maximiza essa separacao.

Frase pronta curta:

> Otsu olha o histograma, testa os limiares possiveis e escolhe o que maximiza
> a separacao estatistica entre fundo e objeto.

Frase pronta mais tecnica:

> Para cada limiar, Otsu divide o histograma em duas classes, calcula o peso e
> a media de cada classe e escolhe o limiar que maximiza a variancia entre
> classes. No meu caso, a ideia e separar caracteres escuros do fundo claro da
> placa.

### Por que Otsu faz sentido na ROI

Dentro da placa, a imagem tende a ter duas classes principais:

- fundo da placa;
- caracteres.

Entao a hipotese de duas classes faz sentido. Nao e perfeita, porque ha sombra,
reflexo, sujeira e compressao, mas e muito melhor do que tentar aplicar Otsu na
cena inteira.

### Por que `THRESH_BINARY_INV`

No codigo:

```python
cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
```

O `THRESH_OTSU` pede para o OpenCV escolher o limiar automaticamente. O `0` no
segundo argumento e ignorado como limiar fixo, porque Otsu calcula o valor.

O `THRESH_BINARY_INV` inverte o resultado. Isso e util porque, em placas, os
caracteres geralmente sao mais escuros que o fundo. Com a inversao, os
caracteres viram branco e o fundo vira preto. Isso facilita componentes
conexos, porque os objetos de interesse ficam como regioes brancas.

Frase pronta:

> Eu inverto a binarizacao para deixar os caracteres como objeto branco sobre
> fundo preto, que e a convencao mais pratica para rotular componentes.

## Abertura morfologica nos caracteres

Depois de Otsu, o codigo aplica abertura com kernel 2x2.

Abertura = erosao seguida de dilatacao.

Efeito esperado:

- remove pontos pequenos de ruido;
- limpa particulas que nao parecem caractere;
- preserva aproximadamente a forma dos objetos maiores.

Por que 2x2:

- e pequeno o bastante para nao destruir letras e numeros;
- e suficiente para remover ruidos muito pequenos da binarizacao.

Limitacao:

- se o caractere estiver muito fino ou quebrado, a erosao pode piorar;
- por isso o kernel nao deve ser grande.

## Componentes conexos

Depois da binarizacao, cada grupo de pixels brancos conectado vira um
componente.

O codigo usa:

```python
cv2.connectedComponentsWithStats(binaria, 8)
```

Conectividade 8 significa que um pixel considera como vizinhos:

- esquerda, direita, cima e baixo;
- tambem as quatro diagonais.

Isso e util para caracteres, porque partes diagonais de letras e numeros devem
continuar pertencendo ao mesmo componente.

O OpenCV retorna para cada componente:

- caixa delimitadora `x, y, w, h`;
- area;
- rotulo;
- centroide, mesmo que o codigo nao use diretamente.

O filtro de caracteres usa proporcoes relativas a ROI:

- altura entre 35% e 95% da altura da ROI;
- largura entre 1.5% e 22% da largura da ROI;
- area minima de 0.3% da area da ROI.

Isso evita aceitar:

- pontinhos de ruido;
- linhas horizontais da placa;
- regioes grandes demais;
- pedacos do fundo.

Depois, os candidatos sao ordenados por `x`, da esquerda para a direita, que e
a ordem natural de leitura da placa.

Frase pronta:

> Depois que a placa vira binaria, cada caractere tende a virar uma mancha
> conectada. Eu uso componentes conexos para transformar manchas de pixels em
> candidatos a letras ou numeros, filtrando por tamanho relativo.

## OCR com Tesseract

A funcao `reconhecer_placa(roi_colorida, caracteres)` combina duas estrategias:

1. OCR por caractere segmentado;
2. OCR da ROI inteira.

Antes do OCR, `_preparar_para_ocr`:

- converte para cinza;
- aumenta a imagem 3 vezes com interpolacao cubica;
- binariza com Otsu.

### Por que aumentar 3 vezes

O Tesseract costuma errar mais quando as letras sao pequenas. Aumentar a imagem
da mais pixels para representar cada traco do caractere.

### Por que whitelist

O OCR e limitado a:

```text
ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789
```

Isso reduz saidas impossiveis para placas brasileiras, como pontuacao,
acentos, simbolos ou letras minusculas.

### Por que ainda existe `limpar_placa`

Mesmo com whitelist, o Tesseract pode devolver quebra de linha, espaco ou caractere de controle junto do texto. Alem disso, o gabarito vem de CSV e pode ter espaco digitado por acidente. `limpar_placa` centraliza essa faxina:

```python
def limpar_placa(texto):
    texto = str(texto).upper()
    return re.sub(r"[^A-Z0-9]", "", texto)
```

Por que manter:

- evita repetir `.upper()` e remocao de lixo em varias funcoes;
- deixa OCR, gabarito, comparacao e texto desenhado no output no mesmo formato;
- protege contra `\n`, espaco e `\x0c` que o Tesseract costuma retornar;
- e uma funcao pequena, entao reduz complexidade espalhada em vez de aumentar.

Como falar:

> A whitelist tenta impedir caracteres invalidos na leitura. `limpar_placa` e a garantia final de formato: transforma qualquer entrada em apenas A-Z e 0-9 antes de comparar ou pontuar.

### O que sao os PSMs

PSM significa Page Segmentation Mode. E o modo como o Tesseract interpreta a
imagem recebida.

No projeto:

- `psm 10`: tenta ler um unico caractere;
- `psm 7`: tenta ler uma linha de texto;
- `psm 8`: tenta ler uma palavra;
- `psm 13`: modo mais bruto para uma linha, com menos processamento interno.

Por que testar varios:

- se a segmentacao separa bem, ler caractere por caractere pode ajudar;
- se a segmentacao falha, ler a ROI inteira pode recuperar a placa;
- placas reais tem ruido, perspectiva e caracteres grudados, entao uma unica
  estrategia nao e robusta.

Depois, `_melhor_texto_placa` escolhe o candidato que mais parece placa
brasileira:

- prefere 7 caracteres;
- da bonus para formato antigo `ABC1234`;
- da bonus para formato Mercosul `ABC1D23`;
- se o OCR devolveu texto longo, testa os 7 primeiros e os 7 ultimos.

Frase pronta:

> O OCR nao detecta a placa. Ele so le uma imagem que o pipeline ja preparou.
> Por isso eu combino segmentacao classica com Tesseract no final.

## Como explicar as etapas 9, 10 e 11

Essas tres imagens parecem parecidas, mas servem para coisas diferentes.

### Etapa 9: `09_roi_binaria_otsu.png`

Esta imagem mostra a ROI depois de virar binaria com Otsu e abertura morfologica.

Trecho real usado para gerar essa etapa:

```python
cinza = cv2.cvtColor(roi_colorida, cv2.COLOR_BGR2GRAY)
cinza = cv2.GaussianBlur(cinza, (3, 3), 0)
_, binaria = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
binaria = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, kernel)
```

Por que isso e feito:

- dentro da ROI, o problema vira separar texto e fundo;
- Otsu escolhe automaticamente o limiar pelo histograma;
- `THRESH_BINARY_INV` deixa caracteres como branco e fundo como preto;
- abertura 2x2 remove pontinhos pequenos de ruido.

Como falar:

> A etapa 9 e a imagem que o algoritmo usa para procurar manchas de caracteres. Ela ainda nao diz quais manchas sao letras boas; ela so transforma a ROI em fundo preto e possiveis caracteres brancos.

### Etapa 10: `10_caracteres_componentes.png`

Esta e a imagem colorida dos componentes aceitos. Ela nao e uma foto nova nem uma etapa de OCR; e uma visualizacao de diagnostico da segmentacao por componentes conexos.

Trecho real:

```python
total_rotulos, rotulos, stats, _ = cv2.connectedComponentsWithStats(binaria, 8)
```

O OpenCV pega a imagem binaria da etapa 9 e rotula cada mancha branca conectada. Depois o codigo filtra por tamanho:

```python
if h < altura * 0.35 or h > altura * 0.95:
    continue
if w < largura * 0.015 or w > largura * 0.22:
    continue
if area < altura * largura * 0.003:
    continue
```

Por que fazemos essa contagem:

- uma placa brasileira tem 7 caracteres;
- candidatos bons devem ter tamanho parecido com letra/numero;
- contar componentes ajuda a saber se a ROI tem sinais de texto;
- na deteccao da placa, uma contagem parecida tambem ajuda a pontuar caixas candidatas;
- na segmentacao, os componentes aceitos viram tentativas de caracteres para o OCR com `psm 10`.

O que ganhamos:

- conseguimos explicar visualmente quais manchas foram consideradas caracteres;
- conseguimos descartar ruido pequeno e regioes grandes demais;
- criamos uma tentativa de leitura caractere por caractere;
- quando essa tentativa falha, ainda temos a leitura da ROI inteira como recuperacao.

Como fica colorido:

```python
imagem_rotulos = np.full((altura, largura, 3), 255, dtype=np.uint8)
cores = [(255, 0, 0), (0, 180, 0), (0, 0, 255), ...]

for indice, (x, y, w, h, _, rotulo) in enumerate(candidatos):
    cor = cores[indice]
    imagem_rotulos[rotulos == rotulo] = cor
    cv2.rectangle(imagem_rotulos, (x, y), (x + w, y + h), cor, 2)
    cv2.putText(imagem_rotulos, str(indice + 1), (x, max(12, y - 3)), ...)
```

A parte principal e esta:

```python
imagem_rotulos[rotulos == rotulo] = cor
```

`rotulos` e uma matriz em que cada pixel sabe a qual componente pertence. Quando o codigo faz `rotulos == rotulo`, ele seleciona todos os pixels daquele componente e pinta com uma cor.

Como falar:

> A etapa 10 e uma visualizacao dos componentes conexos aceitos. Cada cor representa uma mancha que passou nos filtros de tamanho e area. Isso ajuda a explicar a segmentacao e tambem mostra por que o OCR pode acertar ou errar.

### Etapa 11: `11_roi_preparada_ocr.png`

Esta imagem e diferente da etapa 9. Ela e a ROI preparada para leitura da placa inteira pelo Tesseract.

Trecho real:

```python
cinza = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
cinza = cv2.resize(cinza, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
_, binaria = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
```

Diferencas importantes:

- etapa 9: usada para segmentar componentes; usa `THRESH_BINARY_INV`; caracteres ficam brancos;
- etapa 10: visualizacao colorida dos componentes aceitos da etapa 9;
- etapa 11: imagem ampliada 3 vezes para o OCR ler a ROI inteira; usa `THRESH_BINARY`.

Por que a etapa 11 existe:

- o Tesseract costuma ler melhor texto maior;
- a ROI inteira pode salvar casos em que a segmentacao por caracteres ficou ruim;
- por isso o codigo tenta tanto caracteres separados quanto ROI inteira.

Frase pronta:

> A etapa 9 prepara a imagem para segmentar caracteres. A etapa 10 mostra quais componentes foram aceitos. A etapa 11 prepara a ROI inteira para o Tesseract. Entao 9 e 10 sao mais sobre segmentacao; 11 e mais sobre OCR.

## Metricas

O trabalho calcula quatro metricas principais.

### IoU da ROI

IoU significa Intersection over Union, ou intersecao sobre uniao.

Formula mental:

```text
IoU = area de sobreposicao / area total coberta pelas duas caixas
```

Se a caixa prevista e igual a caixa real, IoU = 1. Se nao encostam, IoU = 0.
O trabalho considera acerto de ROI quando `IoU >= 0.5`.

Frase pronta:

> IoU mede se a caixa detectada realmente cobre a mesma regiao que a anotacao
> manual. Eu uso 0.5 porque e um limite comum para considerar uma deteccao
> aceitavel.

### Tipo da placa

Compara:

- tipo previsto pela imagem: Antiga, Mercosul ou Indefinida;
- tipo real inferido pelo formato do gabarito.

Formato usado:

- `ABC1234`: Antiga;
- `ABC1D23`: Mercosul.

### Acuracia por caractere

Usa distancia de edicao. Isso e melhor do que comparar posicao por posicao
quando o OCR adiciona ou remove caracteres.

Exemplo:

- real: `ABC1234`;
- previsto: `ABC124`;
- faltou um caractere, mas muitos ainda estao certos.

A distancia de edicao calcula quantas insercoes, remocoes ou substituicoes
seriam necessarias para transformar uma string na outra. O codigo converte isso
em quantidade estimada de caracteres corretos.

### Placa completa

Conta acerto apenas quando a string inteira prevista e igual ao gabarito limpo.
E a metrica mais dura.

Uma placa com 6 caracteres certos e 1 errado:

- ajuda na acuracia por caractere;
- conta como erro na placa completa.

## Resultados finais

Com 62 imagens:

- ROI: 25/62 = 40,32%.
- Tipo da placa: 37/62 = 59,68%.
- Caracteres: 161/434 = 37,10%.
- Placa completa: 11/62 = 17,74%.

Por grupo:

- Originais: ROI 9/31 = 29,03%; tipo 17/31 = 54,84%; caracteres 54/217 = 24,88%; placa completa 3/31 = 9,68%.
- Recortadas: ROI 16/31 = 51,61%; tipo 20/31 = 64,52%; caracteres 107/217 = 49,31%; placa completa 8/31 = 25,81%.

Interpretacao:

> As imagens recortadas melhoraram principalmente tipo e caracteres, porque
> reduzem distracoes da cena e deixam a placa mais dominante. Mesmo assim, a
> placa completa continua dificil porque um unico erro de OCR ja derruba essa
> metrica.

## Exemplos para mostrar na apresentacao

Os exemplos salvos em `outputs/exemplo_pipeline` foram escolhidos para contar tres casos diferentes. Cada exemplo agora tem 12 imagens, para mostrar o caminho completo:

1. `01_original`: imagem original limpa;
2. `02_redimensionada`: versao menor usada na deteccao;
3. `03_pre_processada`: cinza, equalizacao e Gaussiano;
4. `04_canny_bordas`: mapa de bordas;
5. `05_fechamento_morfologico`: bordas conectadas;
6. `06_candidatos_contornos`: candidatas pontuadas;
7. `07_deteccao_final`: caixa real em azul e prevista em verde;
8. `08_roi`: recorte que segue para tipo, segmentacao e OCR;
9. `09_roi_binaria_otsu`: ROI binarizada para procurar caracteres;
10. `10_caracteres_componentes`: componentes aceitos e coloridos;
11. `11_roi_preparada_ocr`: ROI ampliada e binarizada para OCR;
12. `12_resultado_final`: imagem final com real, prevista, IoU e tipo.

No resultado final, o tipo aparece como `tipo=M` para Mercosul, `tipo=A` para Antiga e `tipo=I` para Indefinida/sem ROI.

### Roteiro para falar olhando as 12 imagens

Use este roteiro quando abrir a pasta `outputs/exemplo_pipeline` e passar imagem por imagem:

1. `01_original`: "Esta e a foto de entrada. Aqui ainda nao tem processamento; e a cena real que o algoritmo recebe."
2. `02_redimensionada`: "Eu reduzo a largura para deixar a deteccao em uma escala mais estavel e barata."
3. `03_pre_processada`: "Aqui a imagem virou cinza, foi equalizada e suavizada; estou preparando a imagem para bordas."
4. `04_canny_bordas`: "Agora aparecem as descontinuidades de intensidade. Placa, caracteres e outros objetos viram bordas."
5. `05_fechamento_morfologico`: "As bordas quebradas foram conectadas com fechamento morfologico, principalmente na horizontal."
6. `06_candidatos_contornos`: "Cada retangulo e uma candidata. O verde e a escolhida; os outros mostram concorrentes que tambem pareciam plausiveis."
7. `07_deteccao_final`: "Aqui comparo caixa real em azul e caixa prevista em verde. Esta etapa mostra se a ROI foi detectada bem."
8. `08_roi`: "Este recorte e o que vai para as etapas seguintes. Se a ROI vier ruim, tipo, segmentacao e OCR ficam prejudicados."
9. `09_roi_binaria_otsu`: "Dentro da ROI, Otsu separa fundo e possiveis caracteres. Ainda nao e OCR."
10. `10_caracteres_componentes`: "Os componentes aceitos ficam coloridos. Isso mostra quais manchas passaram nos filtros de tamanho."
11. `11_roi_preparada_ocr`: "Esta e a ROI ampliada e binarizada para o Tesseract ler a placa inteira."
12. `12_resultado_final`: "Aqui aparece o resumo visual: placa real, placa prevista, IoU e tipo M/A/I."

Frase de fechamento:

> As primeiras etapas procuram a placa na cena inteira. Depois da ROI, o problema muda: eu passo a separar texto do fundo e chamar OCR. Por isso as etapas 9, 10 e 11 parecem parecidas, mas nao servem para a mesma coisa.

### Exemplo 1: acerto - `internet_01.jpg`

Resultado:

- real: `BRA9J14`;
- prevista: `BRA9J14`;
- IoU: aproximadamente `0.65`;
- ROI correta: sim;
- placa completa: sim.

Como explicar:

> Aqui o detector encontrou uma regiao suficientemente sobreposta a placa real. A segmentacao encontrou 7 componentes, mas a leitura caractere por caractere nao foi a melhor tentativa. O OCR da ROI inteira com `psm 8` e `psm 13` leu `BRA9J14`, e essa foi a string escolhida.

Ponto importante: mesmo no caso de acerto, a imagem de caracteres nao precisa ser perfeita. O resultado final veio da combinacao de tentativas.

### Exemplo 2: quase - `rua_02.jpg`

Resultado:

- real: `LWI6A12`;
- prevista: `LWI6AI2`;
- IoU: aproximadamente `0.61`;
- ROI correta: sim;
- placa completa: nao;
- acuracia por caractere: 6 de 7.

Como explicar:

> Aqui a deteccao da ROI foi aceita pelo IoU, mas a caixa ficou grande e pegou bastante area ao redor. A segmentacao por caracteres encontrou poucos componentes uteis, entao a leitura caractere por caractere foi ruim. A ROI inteira, porem, foi lida como `LWI6AI2`. O erro final foi uma confusao visual entre `1` e `I`, que e comum em OCR de placas.

Esse e um bom exemplo para falar que IoU correto nao garante placa completa correta. A deteccao ajudou, mas o OCR ainda pode errar caracteres parecidos.

### Exemplo 3: erro - `internet_15.jpg`

Resultado:

- real: `BEE4R22`;
- prevista: `FZ7`;
- IoU: aproximadamente `0.23`;
- ROI correta: nao;
- placa completa: nao.

Como explicar:

> Aqui a caixa prevista nao ficou bem alinhada com a placa real. Como a ROI ja chega ruim para as etapas seguintes, a segmentacao encontra componentes que nao representam bem os caracteres da placa. As leituras da ROI inteira tambem nao retornaram uma placa boa, entao sobrou a tentativa por caracteres, que gerou `FZ7`.

Esse e um bom exemplo de erro em cascata: quando a deteccao da placa falha, classificacao, segmentacao e OCR passam a trabalhar em cima de uma regiao ruim.

Resumo para falar:

> Os tres exemplos mostram que o pipeline nao e uma sequencia de etapas independentes. Uma ROI boa aumenta a chance de OCR bom, mas nao garante. Uma segmentacao ruim pode ser recuperada pela leitura da ROI inteira. Uma ROI ruim tende a derrubar todo o restante.

## Como justificar os parametros

Importante: nao diga que os parametros sao universais. Eles foram escolhidos
por teste pratico no dataset para manter o pipeline simples e explicavel.

Tabela para lembrar:

| Parametro                |    Valor | Justificativa                                                |
| ------------------------ | -------: | ------------------------------------------------------------ |
| `LARGURA_PROCESSAMENTO`  |      900 | Reduz custo e estabiliza escala de deteccao.                 |
| `CANNY_BAIXO`            |      110 | Mantem bordas fracas conectadas a bordas fortes.             |
| `CANNY_ALTO`             |      260 | Seleciona bordas fortes e reduz ruido.                       |
| `PROPORCAO_MIN`          |      1.6 | Descarta regioes quase quadradas.                            |
| `PROPORCAO_MAX`          |      6.0 | Descarta regioes compridas demais, mas permite perspectiva.  |
| `PROPORCAO_IDEAL`        |     3.07 | Referencia para favorecer formato de placa.                  |
| `AREA_MIN`               |     0.01 | Descarta detalhes pequenos e ruido.                          |
| `AREA_MAX`               |     0.55 | Permite placas grandes nas imagens recortadas.               |
| `KERNEL_LARGURA`         |        5 | Junta bordas proximas na horizontal.                         |
| `KERNEL_ALTURA`          |        2 | Evita juntar regioes verticais demais.                       |
| `MORFOLOGIA_ITERACOES`   |        1 | Evita fundir objetos demais.                                 |
| `COMPONENTES_ESPERADOS`  |        7 | Placas brasileiras tem 7 caracteres.                         |
| `PESO_COMPONENTES`       |      0.3 | Favorece candidatos com texto aparente.                      |
| `PENALIDADE_COMPONENTES` |      0.2 | Penaliza muito menos ou muito mais que 7 componentes.        |
| topo HSV                 |      25% | A faixa azul Mercosul fica no topo.                          |
| azul HSV                 | H 90-135 | Intervalo de matiz azul no OpenCV.                           |
| azul minimo              |       5% | Evita classificar Mercosul por poucos pixels azuis isolados. |

Frase pronta:

> Os parametros nao sao uma verdade matematica geral. Eles foram ajustados por
> experimentos no conjunto anotado, tentando equilibrar acerto e simplicidade.

## Como explicar a funcao de cada arquivo

### `src/ajustes.py`

Centraliza caminhos e parametros. Bom para explicar porque separa numeros da
logica. Se eu quiser testar outro Canny ou outra proporcao, mudo ali sem mexer
na estrutura do pipeline.

### `src/main.py`

Coordena a execucao:

- le CSVs;
- chama o pipeline para cada imagem;
- calcula tipo real;
- monta resultados;
- salva `outputs/resultados.csv` e `outputs/resumo.csv`;
- remove `total_caracteres` do CSV por imagem, porque todas as placas validas tem 7 caracteres;
- mantem o total no resumo, onde `161/434` explica a acuracia global por caractere;
- imprime tabela no terminal;
- no print do terminal, o tipo aparece curto: `M` = Mercosul, `A` = Antiga, `I` = Indefinida/sem ROI.

### `src/pipeline.py`

Contem o processamento de imagem:

- pre-processamento;
- deteccao da placa;
- classificacao do tipo;
- segmentacao de caracteres;
- OCR;
- avaliacao;
- salvamento das imagens de conferencia.

### `src/utils.py`

Funcoes auxiliares:

- abrir e salvar imagem;
- carregar CSVs;
- limpar texto da placa;
- calcular IoU;
- desenhar caixa;
- comparar caracteres.

## Leitura guiada do codigo real

Esta e a parte para estudar olhando o codigo. A pergunta que voce precisa conseguir responder nao e so "o que essa linha faz?", mas tambem "por que essa linha existe neste trabalho?".

### 1. `ajustes.py`: separar decisao experimental da logica

Trecho real:

```python
LARGURA_PROCESSAMENTO = 900

CANNY_BAIXO = 110
CANNY_ALTO = 260

PROPORCAO_MIN = 1.6
PROPORCAO_MAX = 6.0
PROPORCAO_IDEAL = 3.07
AREA_MIN = 0.01
AREA_MAX = 0.55

KERNEL_LARGURA = 5
KERNEL_ALTURA = 2
MORFOLOGIA_ITERACOES = 1

COMPONENTES_ESPERADOS = 7
PESO_COMPONENTES = 0.3
PENALIDADE_COMPONENTES = 0.2
```

Por que fiz assim:

- esses numeros sao parametros de experimento, nao regras universais;
- deixar em `ajustes.py` facilita explicar e alterar sem mexer na pipeline;
- tambem mostra honestidade metodologica: eu testei parametros no conjunto anotado e mantive os que equilibravam resultado e simplicidade.

Como falar:

> Eu separei os parametros da logica para deixar claro o que e tecnica de PDI e o que e ajuste experimental do dataset. Isso facilita defender as escolhas e repetir os testes.

De onde vem:

- Canny e limiarizacao: slides de segmentacao;
- morfologia: slides de processamento morfologico;
- proporcao, area e contornos: slides de representacao e descricao;
- HSV: slides de histogramas/cores.

### 2. `carregar_csvs`: juntar anotacao e gabarito

Trecho real:

```python
anotacoes = pd.read_csv(ajustes.CSV_ANOTACOES)
gabarito = pd.read_csv(ajustes.CSV_GABARITO)
dados = anotacoes.merge(gabarito, on="image_path", how="left")
dados = dados.fillna({"placa": ""})
```

Por que fiz assim:

- `anotacoes.csv` tem a caixa manual `x,y,w,h`;
- `gabarito.csv` tem a placa correta;
- o `merge` junta tudo pela coluna `image_path`, criando uma linha completa por imagem;
- sem isso, o programa nao conseguiria calcular IoU e acerto de OCR automaticamente.

Como falar:

> Eu tenho duas verdades de referencia: a caixa manual para avaliar deteccao e o texto correto para avaliar OCR. O codigo junta as duas tabelas antes de executar a pipeline.

### 3. Redimensionamento: detectar menor, avaliar no tamanho original

Trecho real:

```python
if largura <= ajustes.LARGURA_PROCESSAMENTO:
    return imagem.copy(), 1.0, 1.0

nova_altura = int(altura * ajustes.LARGURA_PROCESSAMENTO / largura)
menor = cv2.resize(imagem, (ajustes.LARGURA_PROCESSAMENTO, nova_altura))
return menor, largura / ajustes.LARGURA_PROCESSAMENTO, altura / nova_altura
```

E depois:

```python
caixa_prevista = _voltar_caixa_original(caixa_menor, escala_x, escala_y)
```

Por que fiz assim:

- detectar em imagem muito grande custa mais e muda a escala das bordas;
- redimensionar para largura 900 deixa os parametros mais estaveis;
- mas a avaliacao precisa comparar com a caixa manual da imagem original;
- por isso o codigo guarda `escala_x` e `escala_y` para voltar a caixa.

Como falar:

> Eu reduzo a imagem para estabilizar a deteccao, mas nao perco a referencia original. A caixa encontrada na imagem menor e reescalada para a imagem original antes de calcular IoU.

### 4. Pre-processamento: cinza, histograma e Gaussiano

Trecho real:

```python
cinza = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
cinza = cv2.equalizeHist(cinza)
return cv2.GaussianBlur(cinza, (5, 5), 0)
```

Por que fiz assim:

- Canny trabalha sobre intensidade, entao a cor nao e necessaria nessa etapa;
- equalizacao espalha os niveis de cinza e melhora contraste global;
- Gaussiano reduz ruido pequeno antes da deteccao de bordas;
- isso segue a ideia dos slides: filtros espaciais preparam a imagem para segmentacao.

Como falar:

> O pre-processamento deixa a imagem mais adequada para bordas: primeiro simplifico para intensidade, depois aumento contraste e suavizo ruido para o Canny responder mais a estruturas reais do que a variacoes pequenas.

### 5. Deteccao: bordas, morfologia e contornos

Trecho real:

```python
bordas = cv2.Canny(pre_processada, ajustes.CANNY_BAIXO, ajustes.CANNY_ALTO)
kernel = cv2.getStructuringElement(
    cv2.MORPH_RECT, (ajustes.KERNEL_LARGURA, ajustes.KERNEL_ALTURA)
)
fechada = cv2.morphologyEx(
    bordas, cv2.MORPH_CLOSE, kernel, iterations=ajustes.MORFOLOGIA_ITERACOES
)
contornos, _ = cv2.findContours(fechada, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
```

O que isso faz no trabalho:

- `Canny` transforma a imagem em mapa de bordas;
- fechamento morfologico junta bordas quebradas;
- `findContours` transforma regioes brancas em objetos candidatos;
- cada objeto pode virar uma caixa candidata a placa.

Por que fiz assim:

- placa tem borda externa e bordas internas dos caracteres;
- uma rede neural acharia a placa direto, mas o enunciado queria PDI classico;
- entao a solucao usa descontinuidade, forma e contorno.

Como falar:

> A deteccao nao procura texto ainda. Ela procura regioes com comportamento visual de placa: muitas bordas, formato retangular e tamanho plausivel.

### 6. Filtro geometrico: nem todo contorno e placa

Trecho real:

```python
x, y, w, h = cv2.boundingRect(contorno)
proporcao = w / h
area_relativa = (w * h) / area_img
if not (ajustes.PROPORCAO_MIN <= proporcao <= ajustes.PROPORCAO_MAX):
    continue
if not (ajustes.AREA_MIN <= area_relativa <= ajustes.AREA_MAX):
    continue
```

Por que fiz assim:

- contorno pode ser farol, grade, janela, sombra ou parachoque;
- proporcao remove objetos muito quadrados ou estreitos;
- area remove ruido pequeno e regioes gigantes;
- `PROPORCAO_IDEAL = 3.07` e referencia porque a placa real e bem mais larga que alta;
- o intervalo e largo porque a foto tem perspectiva, inclinacao e erro de contorno.

Como falar:

> Eu nao espero uma proporcao perfeita na imagem, mas espero plausibilidade. Por isso uso um intervalo largo e deixo 3.07 apenas como referencia de pontuacao.

### 7. Pontuacao: escolher a melhor candidata, nao a maior

Trecho real:

```python
roi_bordas = bordas[y : y + h, x : x + w]
densidade = cv2.countNonZero(roi_bordas) / max(1, w * h)
distancia_proporcao = abs(proporcao - ajustes.PROPORCAO_IDEAL)
componentes = _contar_componentes_texto(imagem[y : y + h, x : x + w])
distancia_componentes = abs(componentes - ajustes.COMPONENTES_ESPERADOS)

pontos = (
    densidade * 2
    + area_relativa * 5
    - distancia_proporcao * 0.05
    + min(componentes, 8) * ajustes.PESO_COMPONENTES
    - distancia_componentes * ajustes.PENALIDADE_COMPONENTES
)
```

Por que fiz assim:

- o maior retangulo nem sempre e a placa;
- uma placa deve ter bordas internas por causa dos caracteres;
- tambem deve ter formato parecido com placa;
- e deve ter quantidade de componentes proxima de 7, porque placas brasileiras tem 7 caracteres.

Como falar:

> A pontuacao combina forma externa e conteudo interno. Nao basta parecer um retangulo; precisa parecer um retangulo com texto.

### 8. Contar componentes de texto dentro da candidata

Esse ponto existe para responder uma pergunta simples: a caixa parece ter texto dentro?

Trecho real:

```python
_, binaria = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
total_rotulos, _, stats, _ = cv2.connectedComponentsWithStats(binaria, 8)
```

O que esta acontecendo:

- a candidata ja passou por proporcao e area;
- agora o codigo recorta so aquela candidata;
- Otsu transforma o recorte em fundo contra manchas;
- componentes conexos contam manchas brancas conectadas;
- os filtros de tamanho tentam manter apenas manchas com cara de letra ou numero.

Por que isso entra na deteccao:

- Canny e morfologia podem encontrar retangulos que nao sao placa;
- farol, grade e parachoque tambem podem ter muitas bordas;
- uma placa, alem de retangular, deve ter sinais internos de caracteres;
- por isso `componentes` aumenta a pontuacao;
- e `distancia_componentes` penaliza caixas muito longe de 7 componentes.

O que isso nao e:

- nao e OCR;
- nao decide quais letras existem;
- nao compara com o gabarito;
- nao precisa acertar exatamente 7 para funcionar;
- so fornece evidencia para escolher uma caixa candidata melhor.

Frase pronta:

> No ponto 8 eu ainda estou detectando a placa, nao lendo a placa. Eu uso Otsu e componentes conexos dentro da caixa candidata para ver se ali existe algo com cara de texto. Isso ajuda a diferenciar uma placa de outro retangulo com bordas.

Essa distincao e boa para a apresentacao, porque mostra que Otsu foi usado no lugar em que a hipotese de duas classes faz mais sentido.

### 9. Classificacao Mercosul vs Antiga

Trecho real:

```python
if roi_colorida is None or roi_colorida.size == 0:
    return "Indefinida"

altura = roi_colorida.shape[0]
faixa = roi_colorida[: max(1, int(altura * 0.25)), :]
hsv = cv2.cvtColor(faixa, cv2.COLOR_BGR2HSV)
azul = cv2.inRange(hsv, (90, 40, 40), (135, 255, 255))
proporcao_azul = cv2.countNonZero(azul) / max(1, azul.size)
return "Mercosul" if proporcao_azul > 0.05 else "Antiga"
```

Por que fiz assim:

- a diferenca visual mais simples da Mercosul e a faixa azul superior;
- olhar apenas 25% superiores reduz interferencia dos caracteres;
- HSV separa melhor matiz, saturacao e brilho;
- 5% evita que poucos pixels azuis isolados virem Mercosul;
- `Indefinida` significa sem ROI, nao um terceiro tipo real de placa.

Como falar:

> Para tipo de placa, eu uso uma regra visual simples e explicavel. Se existe ROI, olho o quarto superior e conto pixels azuis em HSV. Se nao existe ROI, o tipo previsto fica indefinido porque nao ha imagem de placa para analisar.

### 10. Segmentacao de caracteres

Trecho real:

```python
_, binaria = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
binaria = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, kernel)
total_rotulos, rotulos, stats, _ = cv2.connectedComponentsWithStats(binaria, 8)
```

Por que fiz assim:

- dentro da ROI, o problema vira fundo contra caracteres;
- Otsu escolhe automaticamente o limiar pelo histograma;
- `THRESH_BINARY_INV` deixa caracteres como branco e fundo como preto;
- abertura 2x2 remove ruido pequeno;
- componentes conexos transformam manchas brancas em candidatos.

Depois o codigo filtra:

```python
if h < altura * 0.35 or h > altura * 0.95:
    continue
if w < largura * 0.015 or w > largura * 0.22:
    continue
if area < altura * largura * 0.003:
    continue
```

Por que esses filtros:

- caractere nao deve ser baixo demais;
- caractere nao deve ocupar quase a placa inteira;
- pontinho de ruido tem area pequena;
- tudo e relativo ao tamanho da ROI, entao funciona melhor em imagens de escalas diferentes.

Como falar:

> A segmentacao de caracteres usa similaridade: depois da ROI, eu separo pixels por intensidade, limpo ruido e transformo grupos conectados em candidatos a letras ou numeros.

### 11. OCR: varias tentativas e escolha por formato de placa

Trecho real:

```python
config = f"--psm {psm} -c tessedit_char_whitelist={ajustes.WHITELIST}"
texto = pytesseract.image_to_string(imagem, config=config, timeout=8)
```

E na funcao principal do OCR:

```python
por_caractere = "".join(_ocr(_preparar_para_ocr(c), 10)[:1] for c in caracteres)
placa_inteira = _preparar_para_ocr(roi_colorida)
return _melhor_texto_placa(
    [
        por_caractere,
        _ocr(placa_inteira, 7),
        _ocr(placa_inteira, 8),
        _ocr(placa_inteira, 13),
    ]
)
```

Por que fiz assim:

- a segmentacao por caracteres pode falhar se as letras grudam ou quebram;
- a leitura da ROI inteira pode salvar casos em que a imagem de caracteres parece ruim;
- PSM 10 e para caractere unico;
- PSM 7, 8 e 13 tentam interpretar a ROI inteira como linha/palavra;
- a whitelist impede simbolos fora de placa.

Como falar:

> A segmentacao classica gera uma tentativa, mas eu nao dependo so dela. Tambem leio a ROI inteira com modos diferentes do Tesseract e escolho o texto que mais parece uma placa brasileira.

### 12. Escolher o texto que mais parece placa

Essa parte e pos-processamento. Ela nao olha a imagem de novo e nao usa o gabarito. Ela recebe textos que o OCR ja tentou ler e escolhe o mais plausivel.

Trecho real da escolha:

```python
def _melhor_texto_placa(textos):
    candidatos = []
    for texto in textos:
        texto = limpar_placa(texto)
        if not texto:
            continue
        candidatos.append(texto)
        if len(texto) > 7:
            candidatos.append(texto[:7])
            candidatos.append(texto[-7:])

    if not candidatos:
        return ""
    return max(candidatos, key=_pontuar_texto_placa)[:7]
```

Por que testa primeiros e ultimos 7 caracteres:

- as vezes o Tesseract devolve lixo antes ou depois da placa;
- exemplo mental: `XXBRA9J14` ou `BRA9J14S`;
- se eu ignorar isso, uma leitura quase certa perderia por ser longa demais;
- entao o codigo tambem testa uma janela simples com 7 caracteres.

Trecho real da pontuacao:

```python
pontos = min(len(texto), 7) - abs(len(texto) - 7) * 3

if len(texto) == 7:
    antiga = texto[:3].isalpha() and texto[3:].isdigit()
    mercosul = (
        texto[:3].isalpha()
        and texto[3].isdigit()
        and texto[4].isalpha()
        and texto[5:].isdigit()
    )
    if antiga or mercosul:
        pontos += 5
```

Como ler essa formula:

- texto perto de 7 caracteres ganha mais chance;
- texto muito curto ou muito longo perde pontos;
- se tiver exatamente 7 caracteres e formato `ABC1234` ou `ABC1D23`, ganha bonus;
- no final, `max(..., key=_pontuar_texto_placa)` pega o candidato com maior nota.

O ponto mais importante:

> Essa funcao nao sabe a resposta correta. Ela nao compara com `placa_real`. Ela so usa conhecimento do dominio, porque placas brasileiras validas tem 7 caracteres e seguem formatos conhecidos.

Como falar:

> Depois do OCR, eu uso conhecimento do dominio para escolher a string mais plausivel. Isso nao inventa a placa; apenas escolhe entre tentativas que o OCR retornou. Se o OCR nao trouxe uma leitura boa em nenhuma tentativa, essa etapa tambem nao consegue salvar.

### 13. Metricas: como o codigo prova acerto ou erro

Trecho real da ROI:

```python
iou = calcular_iou(caixa_prevista, caixa_real)
```

Dentro do IoU:

```python
inter_area = inter_largura * inter_altura
uniao = area_a + area_b - inter_area
return inter_area / uniao
```

Por que fiz assim:

- IoU mede sobreposicao real entre caixa prevista e caixa manual;
- evita avaliar deteccao apenas no olho;
- `IoU >= 0.5` foi usado como criterio de acerto de ROI.

Trecho real da placa completa:

```python
"acerto_placa": bool(limpar_placa(placa_real))
and limpar_placa(placa_prevista) == limpar_placa(placa_real)
```

Por que essa metrica e dura:

- se 1 caractere erra, a placa completa erra;
- por isso tambem existe acuracia por caractere;
- a acuracia por caractere usa distancia de edicao para lidar com caracteres faltando ou sobrando.

Como falar:

> Eu avalio a pipeline em camadas: ROI mede deteccao, tipo mede classificacao visual, caractere mede erro parcial de OCR, e placa completa mede o caso mais rigoroso.

### 14. Imagens de saida: por que salvar diagnostico

Trecho real:

```python
imagem = desenhar_caixa(original, caixa_real, (255, 0, 0))
imagem = desenhar_caixa(imagem, caixa_prevista, (0, 255, 0))
texto = (
    f"real={limpar_placa(placa_real)}  prev={previsto}  "
    f"IoU={iou:.2f}  tipo={_letra_tipo(tipo)}"
)
```

Por que fiz assim:

- caixa azul mostra a anotacao manual;
- caixa verde mostra a previsao do algoritmo;
- IoU mostra numericamente se a deteccao foi boa;
- tipo `M/A/I` mostra a classificacao visual sem quebrar layout.

Como falar:

> As imagens de saida nao sao so decorativas. Elas sao diagnostico: permitem ver se o erro veio da deteccao da ROI, da classificacao do tipo ou do OCR.

## Pontos fortes do trabalho

- Usa PDI classico, como o enunciado pediu.
- O pipeline e explicavel etapa por etapa.
- As metricas sao calculadas automaticamente.
- A ROI e avaliada com IoU, nao so visualmente.
- O tipo da placa e classificado pela imagem, nao pelo texto.
- O OCR e usado apenas no final, depois de pre-processamento e segmentacao.
- O relatorio mostra resultados e limitacoes, sem esconder os erros.

## Limitacoes honestas

Este e um metodo classico e sensivel a condicoes da imagem.

Ele pode errar quando:

- a placa esta muito inclinada;
- ha reflexo ou sombra forte;
- os caracteres estao muito pequenos;
- a imagem esta borrada;
- existem outros retangulos parecidos com placa;
- a ROI detectada corta parte da placa;
- Otsu nao separa bem fundo e texto;
- componentes de letras se grudam ou se quebram;
- o Tesseract confunde caracteres parecidos, como `O/0`, `I/1`, `B/8`, `S/5`.

Melhorias possiveis:

- corrigir perspectiva da placa antes do OCR;
- usar CLAHE em vez de equalizacao global;
- separar parametros para imagens originais e recortadas;
- aplicar filtros mais fortes de formato de placa;
- usar pos-processamento pelo padrao brasileiro;
- tentar OCR por modelos treinados para placas;
- aumentar e balancear o dataset.

Frase pronta:

> O resultado nao e alto, mas o objetivo do trabalho era aplicar e justificar
> tecnicas classicas de PDI. O pipeline mostra onde cada conceito entra e as
> metricas deixam claras as limitacoes.

## Roteiro curto para apresentar

1. O trabalho implementa um ALPR classico para placas brasileiras.
2. O dataset tem 62 imagens, com caixa manual e gabarito da placa.
3. A imagem e redimensionada para deteccao mais estavel.
4. O pre-processamento converte para cinza, equaliza histograma e suaviza com
   Gaussiano.
5. A deteccao usa Canny porque placas geram bordas fortes no retangulo e nos
   caracteres.
6. O fechamento morfologico junta bordas quebradas usando kernel horizontal
   5x2.
7. Contornos viram caixas candidatas, filtradas por proporcao, area e sinais
   de texto.
8. A ROI e recortada na imagem original para preservar detalhes.
9. O tipo e classificado por HSV olhando a faixa azul superior da placa
   Mercosul.
10. Os caracteres sao segmentados com Otsu, abertura e componentes conexos.
11. O Tesseract le caracteres e ROI inteira; o codigo escolhe o texto que mais
    parece placa brasileira.
12. As metricas avaliam ROI por IoU, tipo, caracteres e placa completa.
13. Os resultados mostram que imagens recortadas ajudam, mas OCR e deteccao
    ainda sao sensiveis a qualidade da imagem.

## Perguntas provaveis e respostas

### Por que nao usar rede neural?

Porque o enunciado proibiu abordagem com IA ou detector end-to-end. O objetivo
era aplicar tecnicas classicas de PDI e conseguir justificar cada etapa.

### Por que Canny e nao so Otsu para detectar a placa?

Na imagem inteira, o histograma mistura carro, rua, sombra, vidro e placa.
Otsu global nao separa bem "placa" e "nao placa". Canny aproveita melhor a
caracteristica da placa como objeto com bordas e formato retangular. Otsu fica
mais apropriado depois, dentro da ROI.

### O que Otsu faz?

Otsu escolhe automaticamente um limiar a partir do histograma. Ele testa os
limiares possiveis e escolhe o que maximiza a variancia entre duas classes,
ou seja, o que separa melhor fundo e objeto.

### Por que a imagem e suavizada antes do Canny?

Porque ruido tambem gera mudanca brusca de intensidade. O Gaussiano reduz
variacoes pequenas para o Canny responder mais as bordas principais.

### Por que usar morfologia depois do Canny?

Porque as bordas podem sair quebradas. O fechamento morfologico conecta
lacunas pequenas e forma regioes mais continuas para extrair contornos.

### Por que o kernel morfologico e 5x2?

Porque a placa e horizontal e mais larga do que alta. Um kernel mais largo
favorece a uniao de bordas no sentido dos caracteres e da placa, sem juntar
tanto na vertical.

### Por que componentes conexos?

Depois da binarizacao, letras e numeros tendem a ser grupos de pixels
conectados. Componentes conexos transformam esses grupos em objetos com caixa,
area e dimensoes que podem ser filtradas.

### Por que usar HSV para tipo de placa?

HSV separa melhor cor, saturacao e brilho. Como a placa Mercosul tem uma faixa
azul no topo, fica mais simples procurar pixels azuis pelo H do HSV do que por
BGR diretamente.

### Por que a acuracia da placa completa e tao baixa?

Porque a metrica e rigorosa: um unico caractere errado ja torna a placa inteira
errada. Alem disso, erros de ROI prejudicam segmentacao e OCR. Por isso tambem
foi calculada acuracia por caractere, que mostra erros parciais.

### O que voce faria para melhorar?

Eu tentaria corrigir perspectiva da ROI, usar CLAHE para contraste local,
separar parametros para imagens originais e recortadas, e aplicar um
pos-processamento mais forte pelo padrao das placas brasileiras.

## Explicacao de termos rapidos

- ROI: regiao de interesse. Aqui, o recorte da placa.
- Histograma: contagem de pixels por nivel de cinza.
- Equalizacao: redistribui intensidades para aumentar contraste.
- Kernel/mascara: pequena janela usada por filtros ou morfologia.
- Gaussiano: filtro de suavizacao com media ponderada pela distancia.
- Segmentacao: dividir a imagem em partes relevantes.
- Limiarizacao: separar pixels em duas classes usando um limiar.
- Otsu: metodo automatico para escolher limiar pelo histograma.
- Borda: mudanca brusca de intensidade entre regioes.
- Canny: detector de bordas com gradiente, afinamento e histerese.
- Morfologia: operacoes baseadas na forma usando elemento estruturante.
- Dilatacao: expande objetos brancos.
- Erosao: reduz objetos brancos.
- Abertura: erosao + dilatacao, remove ruido pequeno.
- Fechamento: dilatacao + erosao, fecha lacunas pequenas.
- Contorno: fronteira de uma regiao segmentada.
- Componente conexo: grupo de pixels conectados.
- Conectividade 8: considera vizinhos laterais e diagonais.
- HSV: espaco de cor com matiz, saturacao e brilho.
- OCR: reconhecimento optico de caracteres.
- IoU: sobreposicao entre caixa prevista e caixa real.
- Distancia de edicao: numero minimo de insercoes, remocoes e substituicoes
  para transformar uma string em outra.

## Fechamento para a apresentacao

Uma boa fala final:

> O pipeline nao tenta resolver placas como uma caixa-preta. Cada etapa reduz
> um problema dificil em uma representacao mais simples: contraste e suavizacao
> para bordas, bordas e morfologia para candidatos, geometria para escolher ROI,
> Otsu e componentes conexos para caracteres, e OCR apenas no final. Os erros
> mostram as limitacoes de um metodo classico em imagens reais, mas tambem
> deixam claro onde cada tecnica de PDI foi aplicada.
