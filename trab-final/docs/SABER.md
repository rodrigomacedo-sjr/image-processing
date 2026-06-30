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

- `KERNEL_LARGURA = 9`;
- `KERNEL_ALTURA = 3`;
- `MORFOLOGIA_ITERACOES = 1`.

O kernel 9x3 e retangular e mais largo que alto. Isso foi escolhido porque uma
placa e mais larga do que alta e os caracteres ficam alinhados na horizontal.
Entao faz sentido juntar mais no sentido horizontal do que vertical.

Usar uma iteracao so evita grudar regioes demais. Se aplicar fechamento varias
vezes, o risco e juntar para-choque, grade, farol ou fundo com a placa.

Frase pronta:

> Depois do Canny eu tenho bordas quebradas. O fechamento 9x3 junta pequenas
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

- `AREA_MIN = 0.001`;
- `AREA_MAX = 0.75`.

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
- `PESO_COMPONENTES = 0.22`;
- `PENALIDADE_COMPONENTES = 0.08`.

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

1. pega os 28% superiores da ROI;
2. converte essa faixa para HSV;
3. cria uma mascara para azul;
4. calcula a proporcao de pixels azuis;
5. se passar de 8%, classifica como Mercosul;
6. caso contrario, classifica como Antiga.

Parametros reais:

- faixa superior: `altura * 0.28`;
- azul em HSV: H entre 90 e 135, S acima de 40, V acima de 40;
- proporcao minima azul: `0.08`.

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

## Como explicar a imagem de caracteres

A imagem `outputs/exemplo_pipeline/*_4_caracteres.png` mostra apenas os componentes conexos aceitos pela segmentacao. Ela e uma imagem de diagnostico: serve para mostrar quais manchas o algoritmo considerou parecidas com letras ou numeros.

Ela nao garante que o OCR final veio desses componentes. No codigo, `reconhecer_placa` tenta quatro leituras:

1. caracteres segmentados individualmente, com `psm 10`;
2. ROI inteira com `psm 7`;
3. ROI inteira com `psm 8`;
4. ROI inteira com `psm 13`.

Depois disso, `_melhor_texto_placa` escolhe a tentativa que mais parece uma placa brasileira. Por isso pode acontecer uma situacao estranha na apresentacao: a imagem colorida de caracteres parece ruim, mas a placa prevista ficou boa. Nesse caso, provavelmente quem acertou foi a leitura da ROI inteira, nao a leitura caractere por caractere.

Isso nao e contradicao; e uma estrategia de recuperacao. A segmentacao por componentes e uma tentativa explicavel de separar letras, mas placas reais tem caracteres grudados, sombras, perspectiva e reflexos. Quando a segmentacao falha, o Tesseract lendo a ROI inteira ainda pode reconhecer o texto pelo formato geral da palavra/linha.

Frase pronta:

> A figura de caracteres mostra a segmentacao classica, mas o OCR final combina essa tentativa com leituras da ROI inteira. Se os componentes parecem ruins e mesmo assim o texto saiu bom, quer dizer que a leitura da ROI inteira salvou o caso.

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

- ROI: 18/62 = 29,03%.
- Tipo da placa: 36/62 = 58,06%.
- Caracteres: 151/434 = 34,79%.
- Placa completa: 8/62 = 12,90%.

Por grupo:

- Originais: tipo 15/31 = 48,39%; caracteres 65/217 = 29,95%.
- Recortadas: tipo 21/31 = 67,74%; caracteres 86/217 = 39,63%.

Interpretacao:

> As imagens recortadas melhoraram principalmente tipo e caracteres, porque
> reduzem distracoes da cena e deixam a placa mais dominante. Mesmo assim, a
> placa completa continua dificil porque um unico erro de OCR ja derruba essa
> metrica.

## Exemplos para mostrar na apresentacao

Os exemplos salvos em `outputs/exemplo_pipeline` agora foram escolhidos para contar tres casos diferentes. Em cada exemplo, a etapa `1_original` e a imagem limpa; a etapa `5_deteccao` e a imagem com caixa real em azul, caixa prevista em verde, placa real, placa prevista, IoU e tipo previsto. O tipo aparece como `tipo=M` para Mercosul, `tipo=A` para Antiga e `tipo=I` para Indefinida.

### Exemplo 1: acerto - `internet_01.jpg`

Resultado:

- real: `BRA9J14`;
- prevista: `BRA9J14`;
- IoU: aproximadamente `0.67`;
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
- prevista: `KCPZ`;
- IoU: aproximadamente `0.23`;
- ROI correta: nao;
- placa completa: nao.

Como explicar:

> Aqui a caixa prevista nao ficou bem alinhada com a placa real. Como a ROI ja chega ruim para as etapas seguintes, a segmentacao encontra componentes que nao representam bem os caracteres da placa. As leituras da ROI inteira tambem nao retornaram uma placa boa, entao sobrou a tentativa por caracteres, que gerou `KCPZ`.

Esse e um bom exemplo de erro em cascata: quando a deteccao da placa falha, classificacao, segmentacao e OCR passam a trabalhar em cima de uma regiao ruim.

Resumo para falar:

> Os tres exemplos mostram que o pipeline nao e uma sequencia de etapas independentes. Uma ROI boa aumenta a chance de OCR bom, mas nao garante. Uma segmentacao ruim pode ser recuperada pela leitura da ROI inteira. Uma ROI ruim tende a derrubar todo o restante.

## Como justificar os parametros

Importante: nao diga que os parametros sao universais. Eles foram escolhidos
por teste pratico no dataset para manter o pipeline simples e explicavel.

Tabela para lembrar:

| Parametro | Valor | Justificativa |
| --- | ---: | --- |
| `LARGURA_PROCESSAMENTO` | 900 | Reduz custo e estabiliza escala de deteccao. |
| `CANNY_BAIXO` | 110 | Mantem bordas fracas conectadas a bordas fortes. |
| `CANNY_ALTO` | 260 | Seleciona bordas fortes e reduz ruido. |
| `PROPORCAO_MIN` | 1.6 | Descarta regioes quase quadradas. |
| `PROPORCAO_MAX` | 6.0 | Descarta regioes compridas demais, mas permite perspectiva. |
| `PROPORCAO_IDEAL` | 3.07 | Referencia para favorecer formato de placa. |
| `AREA_MIN` | 0.001 | Descarta detalhes pequenos e ruido. |
| `AREA_MAX` | 0.75 | Permite placas grandes nas imagens recortadas. |
| `KERNEL_LARGURA` | 9 | Junta bordas proximas na horizontal. |
| `KERNEL_ALTURA` | 3 | Evita juntar regioes verticais demais. |
| `MORFOLOGIA_ITERACOES` | 1 | Evita fundir objetos demais. |
| `COMPONENTES_ESPERADOS` | 7 | Placas brasileiras tem 7 caracteres. |
| `PESO_COMPONENTES` | 0.22 | Favorece candidatos com texto aparente. |
| `PENALIDADE_COMPONENTES` | 0.08 | Penaliza muito menos ou muito mais que 7 componentes. |
| topo HSV | 28% | A faixa azul Mercosul fica no topo. |
| azul HSV | H 90-135 | Intervalo de matiz azul no OpenCV. |
| azul minimo | 8% | Evita classificar Mercosul por poucos pixels azuis isolados. |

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
- mantem o total no resumo, onde `151/434` explica a acuracia global por caractere;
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
   9x3.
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

### Por que o kernel morfologico e 9x3?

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
