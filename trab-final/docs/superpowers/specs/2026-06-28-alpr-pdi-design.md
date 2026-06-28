# Sistema ALPR com PDI Classico - Design

## Objetivo

Construir um pipeline simples de reconhecimento de placas brasileiras usando tecnicas classicas de processamento de imagens. O projeto deve cumprir todos os itens do enunciado: dataset anotado, pre-processamento, deteccao da placa, classificacao Antiga/Mercosul, segmentacao de caracteres, OCR e metricas.

O foco e entregar algo real, curto e apresentavel. A meta pratica e tentar chegar em 80-90% de acerto por caractere em um dataset pequeno e bem escolhido, aceitando que a acuracia de placa completa pode ser menor.

## Abordagem Escolhida

Usar uma solucao intermediaria: simples o suficiente para explicar, mas robusta o bastante para atender o trabalho.

O codigo vai usar:

- OpenCV para leitura, filtros, bordas, morfologia, contornos, componentes conexos e desenho das saidas.
- NumPy para manipulacao das matrizes de imagem.
- pytesseract para OCR depois do pre-processamento e da segmentacao.
- pandas para ler CSVs e calcular metricas de forma direta.

Nao serao usadas redes neurais, APIs pagas ou detectores prontos de placa.

## Estrutura de Pastas

```text
trab-final/
  ajustes.py
  main.py
  requirements.txt
  .env.example
  src/
    utils.py
    pipeline.py
  docs/
    README.md
    RELATORIO.md
    HUMANO.md
    ENTENDER.md
    especificacoes/
  inputs/
    imagens/
    anotacoes.csv
    gabarito.csv
  outputs/
    etapas/
    recortes/
    caracteres/
    resultados.csv
```

`main.py` sera o unico comando principal: `python main.py`.

`ajustes.py` tera os numeros que podem ser alterados: pasta de imagens, imagem escolhida para exibir etapas, limites de area/proporcao da placa, tamanho dos kernels, parametros do Canny e modo do OCR.

`src/utils.py` tera funcoes pequenas para abrir imagem, salvar imagem, desenhar caixas, calcular IoU e limpar texto de placa.

`src/pipeline.py` tera as funcoes principais, organizadas perto das letras do enunciado.

## Dataset

O dataset tera imagens brasileiras nos formatos Antigo e Mercosul.

Plano de coleta:

- Buscar inicialmente cerca de 30 imagens publicas da internet, priorizando placas brasileiras frontais, visiveis e com angulos leves.
- Depois adicionar as fotos autorais tiradas pelo usuario.
- Manter no resultado final um conjunto pequeno e honesto, com imagens suficientes para testar variedade sem complicar a apresentacao.

Arquivos:

- `inputs/anotacoes.csv`: formato exigido pelo professor, com `image_path,x,y,w,h`.
- `inputs/gabarito.csv`: arquivo auxiliar para avaliacao do OCR, com `image_path,placa`.

A anotacao da caixa da placa sera manual, usando LabelImg, Roboflow ou ferramenta simples equivalente. Isso e necessario porque o enunciado pede bounding boxes.

## Pipeline

### A. Conjunto de Dados

Ler imagens de `inputs/imagens/`, ler as caixas reais de `inputs/anotacoes.csv` e ler as placas corretas de `inputs/gabarito.csv`.

### B. Pre-processamento

Converter a imagem para tons de cinza, aplicar equalizacao simples de contraste e borramento leve para reduzir ruido. Quando necessario, usar aguçamento moderado.

Base teorica usada no relatorio: filtros suavizam ruido antes da deteccao de bordas; equalizacao ajuda quando a iluminacao esta irregular.

### C. Deteccao da Placa

Usar Canny para bordas, fechamento morfologico para juntar regioes alongadas e contornos para encontrar candidatos retangulares. A escolha do candidato usa criterios simples:

- proporcao largura/altura parecida com placa;
- area minima e maxima em relacao a imagem;
- retangulo aproximadamente horizontal;
- maior concentracao de bordas internas.

A saida sera a ROI da placa. Se nenhum candidato bom for encontrado, o programa registra falha e segue para a proxima imagem.

### D. Classificacao Antiga vs Mercosul

Classificar o recorte por uma heuristica simples baseada em cor e proporcao:

- Mercosul tende a ter faixa azul superior;
- placa antiga tende a ser mais branca/cinza sem faixa azul forte.

A classificacao sera usada no relatorio e podera ajustar levemente o OCR, mas nao precisa ser perfeita para o restante funcionar.

### E. Segmentacao de Caracteres

Binarizar a ROI com Otsu ou limiar adaptativo, aplicar morfologia pequena e encontrar componentes conexos. Filtrar componentes por area, altura, largura e posicao. Ordenar da esquerda para a direita.

Tambem salvar uma imagem da ROI com cada caractere colorido/rotulado, como pedido no item H.

### F. OCR

Usar Tesseract com whitelist de letras e numeros. O caminho principal sera OCR sobre a placa pre-processada. Quando a segmentacao gerar caracteres aceitaveis, tambem tentar OCR por caractere e comparar.

O texto final sera limpo para manter apenas `A-Z` e `0-9`.

### G. Metricas

Calcular:

- IoU entre caixa detectada e caixa anotada.
- acerto de deteccao quando `IoU >= 0.5`.
- precisao de deteccao no dataset.
- acuracia por caractere comparando texto previsto com gabarito.
- acuracia de placa completa quando a string inteira bater.

### H. Saida

Para todas as imagens:

- imprimir no terminal a placa prevista, placa correta, IoU e se acertou a placa completa;
- salvar `outputs/resultados.csv`.

Para uma imagem escolhida em `ajustes.py`:

- salvar imagem original com caixa;
- imagem pre-processada;
- ROI da placa;
- caracteres segmentados coloridos.

## Documentos

`docs/README.md` explicara como instalar dependencias e rodar.

`docs/RELATORIO.md` sera o texto base para colar no Google Docs. Ele deve incluir fundamentacao curta sobre filtros, Canny, limiarizacao, Otsu, morfologia, contornos, componentes conexos, IoU e OCR. Tambem indicara onde inserir imagens geradas em `outputs/`.

`docs/HUMANO.md` tera apenas as tarefas manuais do usuario:

- tirar fotos;
- baixar ou selecionar imagens;
- anotar caixas;
- preencher placa correta no CSV;
- ajustar alguns numeros em `ajustes.py`;
- verificar resultados e escolher exemplos para o relatorio.

`docs/ENTENDER.md` nao sera entregue. Ele explicara cada biblioteca, arquivo, funcao e trecho importante do codigo para ajudar na apresentacao.

## Riscos e Limites

O metodo pode falhar em imagens com placa muito inclinada, reflexo forte, baixa resolucao, sujeira, oclusao ou fundo com muitos retangulos parecidos.

O objetivo nao e esconder essas falhas. O relatorio tera uma analise curta dizendo que o metodo depende de bordas, contraste e formato retangular, por isso funciona melhor em imagens frontais e iluminadas.

## Criterio de Pronto

O projeto estara pronto quando:

- todos os arquivos principais existirem;
- `python main.py` rodar sem passos extras alem da instalacao;
- o programa processar todas as imagens em `inputs/imagens/`;
- o terminal mostrar OCR, IoU, acuracia por caractere e acuracia de placa completa;
- `outputs/` tiver imagens das etapas para pelo menos uma placa;
- `docs/RELATORIO.md`, `docs/README.md`, `docs/HUMANO.md` e `docs/ENTENDER.md` estiverem escritos em linguagem simples.
