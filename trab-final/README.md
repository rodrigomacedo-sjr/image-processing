# Trabalho Final de PDI - Reconhecimento de Placas

Programa para localizar e ler placas brasileiras usando OpenCV e Tesseract. A deteccao usa tecnicas classicas de PDI (Processamento Digital de Imagens): pre-processamento, Canny, morfologia, contornos, segmentacao e componentes conexos. Esse tipo de sistema tambem e chamado de ALPR (Automatic License Plate Recognition).

## Instalar

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
sudo apt install tesseract-ocr
```

As versoes das bibliotecas Python estao fixadas em `requirements.txt`.

## Preparar os dados

As imagens ficam em `inputs/imagens/`.

As caixas manuais ficam em `inputs/anotacoes.csv`:

```csv
image_path,x,y,w,h
internet_01.jpg,120,300,260,70
```

O texto correto das placas fica em `inputs/gabarito.csv`:

```csv
image_path,placa
internet_01.jpg,ABC1D23
```

## Rodar

```bash
.venv/bin/python src/main.py
```

O programa roda todas as imagens anotadas, imprime uma tabela no terminal e limpa as saídas anteriores em `outputs/`.

Arquivos principais de saída:

- `outputs/resultados.csv`: tabela por imagem, com placa real, placa prevista, IoU (sobreposicao das caixas) e metricas;
- `outputs/resumo.csv`: resumo das métricas para total, originais e roubadas, incluindo acerto do tipo;
- `outputs/deteccoes/`: uma imagem por placa, com caixa manual em azul e caixa detectada em verde;
- `outputs/exemplo_pipeline/`: exemplos extras de conferência com as etapas original, pre-processada, ROI (regiao da placa), caracteres e deteccao final.

## Relatorio

O relatorio em LaTeX fica em `docs/relatorio.tex`. Para compilar:

```bash
pdflatex -output-directory docs docs/relatorio.tex
```

O PDF fica em `docs/relatorio.pdf`.
