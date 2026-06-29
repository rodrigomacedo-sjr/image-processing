# Material Para Entender e Apresentar

Este arquivo nao deve ser entregue. Ele serve para estudar o codigo e explicar o trabalho.

## Ideia geral

O programa tenta resolver o trabalho em etapas simples:

1. ler as imagens e os CSVs;
2. melhorar a imagem;
3. procurar uma regiao com formato de placa;
4. classificar o tipo de placa;
5. separar possiveis caracteres;
6. mandar a placa para OCR;
7. calcular as metricas, incluindo ROI, tipo, caracteres e placa completa.

A deteccao da placa usa PDI (Processamento Digital de Imagens) classico: bordas, morfologia, contornos, limiarizacao e componentes conexos. O Tesseract entra apenas no final, para OCR (Optical Character Recognition), isto e, para ler o texto da ROI (Region of Interest) da placa.

## Bibliotecas

`cv2` e o OpenCV. E a biblioteca principal de processamento de imagens. No projeto ela abre e salva imagens, converte BGR (azul, verde e vermelho, ordem usada pelo OpenCV) para cinza ou HSV (matiz, saturacao e valor), equaliza histograma, aplica Gaussian Blur, acha bordas com Canny, faz morfologia, encontra contornos, desenha caixas e rotula componentes conexos.

`numpy` trabalha com matrizes. Uma imagem e uma matriz de pixels. O codigo usa isso para recortar a ROI com `imagem[y:y+h, x:x+w]`, criar imagens em branco e manipular regioes da imagem.

`pandas` le os CSVs (Comma-Separated Values) de anotacao e gabarito, junta os dois pelo nome da imagem e salva `outputs/resultados.csv` e `outputs/resumo.csv`.

`pytesseract` chama o Tesseract OCR instalado no sistema. Ele nao detecta a placa sozinho: recebe a ROI ja encontrada pelo pipeline classico e tenta transformar a imagem em texto.

`os` e `shutil` cuidam de pastas e arquivos. O `main.py` usa essas bibliotecas para limpar as saidas antigas e salvar uma execucao nova.

`re` e usado em `limpar_placa`, para remover qualquer caractere que nao seja letra maiuscula ou numero.

## `src/ajustes.py`

Este arquivo concentra os numeros que podem mudar sem mexer na logica. A ideia para explicar e: os valores controlam o que o codigo considera parecido com uma placa.

`RAIZ` guarda a pasta principal do projeto. `PASTA_IMAGENS`, `CSV_ANOTACOES`, `CSV_GABARITO` e `PASTA_SAIDA` usam essa raiz para encontrar entradas e saidas mesmo se o comando for chamado de outra pasta.

`IMAGENS_EXEMPLO` lista as imagens em que o programa salva as etapas completas do pipeline. O programa roda todas as 62 imagens, mas so salva as etapas visuais completas para alguns exemplos.

`LARGURA_PROCESSAMENTO = 900` reduz imagens muito grandes antes da deteccao. Isso deixa o processamento mais rapido e evita que fotos enormes mudem muito a escala dos filtros. Depois a caixa detectada volta para a escala original.

`CANNY_BAIXO = 110` e `CANNY_ALTO = 260` controlam os limiares do detector de bordas. Se os valores forem baixos demais, aparece muito ruido. Se forem altos demais, bordas fracas da placa somem.

`PROPORCAO_MIN = 1.6`, `PROPORCAO_MAX = 6.0` e `PROPORCAO_IDEAL = 3.3` controlam o formato aceito. Placas sao retangulos mais largos do que altos; por isso regioes muito quadradas ou estreitas sao descartadas.

`AREA_MIN = 0.0005` e `AREA_MAX = 0.75` controlam o tamanho relativo da regiao candidata. O `AREA_MAX` ficou alto porque o dataset tem fotos recortadas em que a placa ocupa boa parte da imagem.

`KERNEL_LARGURA = 9` e `KERNEL_ALTURA = 3` definem o elemento de morfologia. Ele e mais largo do que alto para juntar bordas na horizontal, que e o sentido natural da placa e dos caracteres.

`MORFOLOGIA_ITERACOES = 1` aplica o fechamento uma vez. Mais iteracoes juntavam regioes demais em alguns casos.

`COMPONENTES_ESPERADOS = 7` usa o fato de placas brasileiras terem 7 caracteres. `PESO_COMPONENTES` favorece candidatos com varios componentes parecidos com letras/numeros. `PENALIDADE_COMPONENTES` tira pontos de candidatos com muito menos ou muito mais componentes.

`WHITELIST` limita o OCR a letras maiusculas e numeros, que sao os caracteres esperados em placas.


## Como os valores finais foram escolhidos

Nao existe garantia matematica de que esses sao os melhores valores possiveis. O que fizemos foi uma busca pratica dentro de configuracoes simples, para manter o codigo explicavel.

Primeiro, o pipeline usava filtros bons para fotos inteiras, mas ruins para imagens recortadas. O problema principal era `AREA_MAX = 0.15`: nas imagens recortadas, a placa podia ocupar uma parte grande da imagem e acabava sendo descartada.

Depois testamos combinacoes de parametros, variando principalmente:

- proporcao minima e maxima da placa;
- area minima e maxima da caixa;
- tamanho do kernel morfologico;
- alguns limiares ligados aos componentes de texto.

A melhor configuracao simples para deteccao foi a atual: `PROPORCAO_MIN = 1.6`, `PROPORCAO_MAX = 6.0`, `AREA_MAX = 0.75` e kernel `9x3`. Ela chegou a 18 acertos de ROI em 62 imagens usando `IoU >= 0.5`. IoU (Intersection over Union) mede a sobreposicao entre a caixa prevista e a caixa manual. Antes desse ajuste eram 13 acertos.

Tambem testamos uma deteccao alternativa por limiarizacao/Otsu e componentes de texto, mas ela ficou pior na ROI. Por isso a versao final manteve Canny + morfologia + contornos.

No OCR, testamos chamar o Tesseract de algumas formas. Ler a ROI inteira com `psm 7`, `psm 8` e `psm 13` ajudou em varias placas, entao a versao final combina a leitura dos caracteres segmentados com leituras da ROI inteira. Uma regra extra para trocar letras e numeros parecidos (`O/0`, `I/1`, `S/5`) foi testada, mas piorou o resultado final, entao nao entrou.

Ponto para comentar: da para melhorar mais, mas provavelmente exigiria mais codigo, por exemplo corrigir perspectiva, separar parametros para fotos inteiras e recortes, tratar reflexos, ou fazer pos-processamento mais forte por formato de placa. Para o objetivo do trabalho, a configuracao final foi a melhor entre as alternativas simples testadas.

## Checklist do enunciado

A. Conjunto de dados: `inputs/imagens`, `inputs/anotacoes.csv` e `inputs/gabarito.csv`.

B. Pre-processamento: cinza, equalizacao de histograma e Gaussian Blur.

C. Deteccao da placa: Canny, morfologia, contornos e filtros geometricos.

D. Classificacao da placa: regra em HSV para separar Mercosul e Antiga.

E. Segmentacao de caracteres: Otsu e componentes conexos.

F. OCR: Tesseract depois da ROI processada.

G. Metricas: IoU, acuracia do tipo, acuracia por caractere e acuracia da placa completa.

H. Saida: tabela no terminal, `outputs/resultados.csv`, `outputs/resumo.csv`, deteccoes e exemplos do pipeline. O resumo mostra X/Y e porcentagem para cada metrica.

## `src/main.py`

`printar_linha(resultado, largura_nome)` mostra no terminal o resultado de uma imagem, mantendo a tabela alinhada mesmo com nomes longos. A coluna `T` indica se o tipo da placa foi classificado corretamente.

`printar_resumo(resumo)` mostra as contagens e porcentagens finais. Exemplo: `18/62 29.03%` significa 18 acertos em 62 imagens. Nos textos formatados do Python, `<` alinha a esquerda, `>` alinha a direita, `^` centraliza, o numero define a largura da coluna e `.2f` mostra duas casas decimais.

`tipo_real_da_placa(placa)` usa o formato do gabarito para saber se a placa real e Antiga ou Mercosul. `ABC1234` e Antiga; `ABC1D23` e Mercosul. O algoritmo classifica pela imagem, mas a avaliacao precisa desse tipo real para comparar.

`main()` e o fluxo principal. Ele le os CSVs, chama `processar_imagem` para cada imagem, salva `outputs/resultados.csv`, salva `outputs/resumo.csv` e imprime o resumo por grupo. Os arquivos com `_roubada` entram no grupo `roubada`.

## `src/utils.py`

`abrir_imagem(caminho)` abre uma imagem com OpenCV.

`salvar_imagem(caminho, imagem)` cria a pasta se precisar e salva a imagem.

`carregar_csvs()` junta `inputs/anotacoes.csv` e `inputs/gabarito.csv` pelo nome da imagem.

`limpar_placa(texto)` deixa apenas letras maiusculas e numeros.

`calcular_iou(caixa_a, caixa_b)` mede a sobreposicao entre duas caixas. `1.0` seria perfeito; `0.0` significa sem sobreposicao.

`desenhar_caixa(imagem, caixa, cor)` desenha um retangulo na imagem.

`comparar_caracteres(previsto, correto)` compara a placa lida com a placa real usando distancia de edicao. Isso estima quantos caracteres ficaram corretos mesmo quando algum caractere falta ou sobra.

## `src/pipeline.py`

`pre_processar(imagem)` converte para cinza, equaliza o histograma e aplica Gaussian Blur. Isso melhora contraste e reduz ruido antes das bordas.

`detectar_placa(imagem, pre_processada)` usa Canny para achar bordas, fechamento morfologico para juntar partes proximas e contornos para achar retangulos candidatos. O loop principal pega os maiores contornos, transforma cada um em uma caixa e joga fora caixas com proporcao ou area muito improvaveis para placa. Depois pontua os candidatos por densidade de bordas, area, proximidade da proporcao ideal e quantidade de componentes parecidos com caracteres.

`_voltar_caixa_original(caixa, escala_x, escala_y)` existe porque a deteccao roda na imagem reduzida. Ela multiplica a caixa pela escala correta para comparar com a anotacao original.

`_contar_componentes_texto(roi)` ajuda a escolher a melhor candidata a placa. A regiao candidata vira uma imagem binaria e o OpenCV conta manchas conectadas. Uma regiao com algo parecido com 7 letras/numeros ganha pontos; regioes sem texto aparente perdem forca.

`classificar_tipo_placa(roi_colorida)` olha a parte superior da placa em HSV (Hue, Saturation, Value). Se tiver bastante azul, marca como Mercosul; caso contrario, Antiga. Essa classificacao usa a imagem, nao o texto reconhecido pelo OCR.

`segmentar_caracteres(roi_colorida)` transforma a ROI em imagem binaria usando Otsu, encontra componentes conexos e filtra regioes com tamanho parecido com caracteres. Cada componente tem uma caixa, uma area e um rotulo. O codigo guarda os candidatos validos, ordena da esquerda para a direita e cria uma imagem colorida apenas para mostrar a segmentacao no output.

`reconhecer_placa(roi_colorida, caracteres)` aumenta a imagem, binariza e chama o Tesseract. Ele tenta a leitura por caracteres segmentados e tambem a leitura da placa inteira com configuracoes simples do Tesseract. A ROI continua vindo da deteccao classica; o OCR da placa inteira entra como apoio quando a segmentacao separa mal os caracteres.

`_preparar_para_ocr(imagem)` deixa a entrada maior e binaria, porque o Tesseract costuma errar mais em letras pequenas ou com pouco contraste.

`_ocr(imagem, psm)` chama o Tesseract com uma configuracao simples. `psm` significa Page Segmentation Mode: e o modo de leitura do Tesseract. No projeto, `psm 10` tenta ler um caractere isolado, e `psm 7`, `8` e `13` tentam ler a placa inteira como linha, palavra ou texto bruto.

`_melhor_texto_placa(textos)` compara as tentativas de OCR e escolhe a que tem tamanho e formato mais parecidos com placa brasileira. Se o OCR devolve texto grande demais, o codigo tambem testa os 7 primeiros e os 7 ultimos caracteres, porque a placa correta deve ter 7 caracteres.

`avaliar_resultado(caixa_prevista, caixa_real, placa_prevista, placa_real)` calcula IoU, acerto da ROI, acuracia por caractere e acerto exato da placa. O acerto do tipo e adicionado no `main.py`, comparando `tipo` com `tipo_real`.

`_salvar_deteccao(...)` gera a imagem de conferencia em `outputs/deteccoes`, com caixa real em azul, caixa prevista em verde, placa real, placa prevista e IoU.

`_salvar_etapas(...)` salva os exemplos do pipeline: imagem com caixas, pre-processamento, ROI, caracteres segmentados e deteccao final.

`processar_imagem(caminho, caixa_real, placa_real, salvar_etapas)` junta todas as etapas para uma imagem. Primeiro abre e redimensiona a imagem para detectar mais rapido. Depois volta a caixa para a escala original, recorta a ROI na imagem original para preservar detalhe, classifica o tipo, segmenta caracteres, chama o OCR e calcula as metricas. Se `salvar_etapas` for verdadeiro, salva as figuras usadas no relatorio.

## Resultados finais para lembrar

No total, com 62 imagens:

- ROI: 18/62 = 29,03%.
- Tipo da placa: 34/62 = 54,84%.
- Caracteres: 151/434 = 34,79%.
- Placa completa: 8/62 = 12,90%.

Separando por grupo:

- Originais: tipo 13/31 = 41,94%; caracteres 65/217 = 29,95%.
- Roubadas: tipo 21/31 = 67,74%; caracteres 86/217 = 39,63%.

Interpretacao simples: aproximar a regiao da placa ajudou principalmente na classificacao do tipo e no OCR por caractere, mas ainda nao resolveu todos os erros de deteccao e leitura.

## Conceitos para falar na apresentacao

Segmentacao e dividir a imagem em partes com significado para o problema. Aqui, a parte importante e a placa.

Bordas sao mudancas fortes de intensidade. A placa costuma gerar muitas bordas por causa do retangulo e dos caracteres.

Canny detecta bordas depois de suavizar a imagem. Isso reduz ruido e melhora a localizacao das bordas.

Morfologia trabalha com formas. O fechamento ajuda a unir bordas proximas, formando regioes mais retangulares.

Contornos sao fronteiras de regioes. O codigo escolhe contornos com proporcao e area parecidas com uma placa.

Otsu escolhe automaticamente um limiar para separar claro e escuro usando o histograma da imagem.

Componentes conexos sao grupos de pixels ligados. Depois da binarizacao, cada letra tende a aparecer como um grupo.

IoU (Intersection over Union) compara a caixa detectada com a caixa real. O trabalho considera acerto quando `IoU >= 0.5`.

OCR transforma imagem de texto em texto digitado. No projeto, ele nao encontra a placa sozinho; ele so le a ROI preparada pelo pipeline.

## Roteiro curto de fala

1. O dataset tem placas brasileiras anotadas manualmente.
2. A imagem e convertida para cinza, equalizada e suavizada.
3. O Canny encontra bordas.
4. A morfologia junta bordas proximas.
5. Os contornos sao filtrados por forma e area.
6. A melhor regiao vira a ROI da placa.
7. A faixa azul ajuda a separar Mercosul de placa antiga. A taxa final desse tipo foi 34/62, ou 54,84%.
8. Otsu e componentes conexos segmentam caracteres.
9. O Tesseract le o texto da ROI preparada.
10. As metricas mostram acerto da ROI, acerto do tipo, acerto por caractere e acerto da placa completa, separando total, imagens originais e roubadas.
