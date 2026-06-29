from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

PASTA_IMAGENS = str(RAIZ / "inputs" / "imagens")
CSV_ANOTACOES = str(RAIZ / "inputs" / "anotacoes.csv")
CSV_GABARITO = str(RAIZ / "inputs" / "gabarito.csv")
PASTA_SAIDA = str(RAIZ / "outputs")

# Imagens usadas para salvar exemplos do pipeline
IMAGENS_EXEMPLO = [
    "internet_01.jpg",
    "internet_01_roubada.jpg",
    "rua_02.jpg",
    "internet_15.jpg",
]

# Reduz imagens grandes para acelerar e estabilizar o processamento
LARGURA_PROCESSAMENTO = 900

# Bordas usadas na deteccao da placa.
CANNY_BAIXO = 110
CANNY_ALTO = 260

# Filtros geometricos para candidatos a placa
PROPORCAO_MIN = 1.6
PROPORCAO_MAX = 6.0
PROPORCAO_IDEAL = 3.3
AREA_MIN = 0.0005
AREA_MAX = 0.75

# Fechamento morfologico para juntar bordas proximas
KERNEL_LARGURA = 9
KERNEL_ALTURA = 3
MORFOLOGIA_ITERACOES = 1

# Quantos componentes parecidos com caracteres esperamos
COMPONENTES_ESPERADOS = 7
PESO_COMPONENTES = 0.22
PENALIDADE_COMPONENTES = 0.08

# Caracteres aceitos no OCR das placas
WHITELIST = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
