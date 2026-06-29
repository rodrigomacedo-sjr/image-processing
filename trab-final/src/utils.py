import os
import re

import ajustes


def abrir_imagem(caminho):
    import cv2

    imagem = cv2.imread(caminho)
    if imagem is None:
        raise FileNotFoundError(f"Imagem nao encontrada: {caminho}")
    return imagem


def salvar_imagem(caminho, imagem):
    import cv2

    pasta = os.path.dirname(caminho)
    if pasta:
        os.makedirs(pasta, exist_ok=True)
    cv2.imwrite(caminho, imagem)


def carregar_csvs():
    import pandas as pd

    anotacoes = pd.read_csv(ajustes.CSV_ANOTACOES)
    gabarito = pd.read_csv(ajustes.CSV_GABARITO)
    dados = anotacoes.merge(gabarito, on="image_path", how="left")
    dados = dados.fillna({"placa": ""})
    return dados


def limpar_placa(texto):
    texto = str(texto).upper()
    return re.sub(r"[^A-Z0-9]", "", texto)


# Intersection Over Union
def calcular_iou(caixa_a, caixa_b):
    # IoU = area da intersecao / area da uniao entre as duas caixas
    if not caixa_a or not caixa_b:
        return 0.0

    ax, ay, aw, ah = caixa_a
    bx, by, bw, bh = caixa_b

    x1 = max(ax, bx)
    y1 = max(ay, by)
    x2 = min(ax + aw, bx + bw)
    y2 = min(ay + ah, by + bh)

    inter_largura = max(0, x2 - x1)
    inter_altura = max(0, y2 - y1)
    inter_area = inter_largura * inter_altura

    area_a = max(0, aw) * max(0, ah)
    area_b = max(0, bw) * max(0, bh)
    uniao = area_a + area_b - inter_area

    if uniao <= 0:
        return 0.0
    return inter_area / uniao


def desenhar_caixa(imagem, caixa, cor=(0, 255, 0)):
    import cv2

    copia = imagem.copy()
    if caixa:
        x, y, w, h = [int(v) for v in caixa]
        cv2.rectangle(copia, (x, y), (x + w, y + h), cor, 2)
    return copia


def comparar_caracteres(previsto, correto):
    previsto = limpar_placa(previsto)
    correto = limpar_placa(correto)
    total = max(len(previsto), len(correto))
    if total == 0:
        return 0, 0, 0.0

    anterior = list(range(len(correto) + 1))
    for i, char_previsto in enumerate(previsto, start=1):
        atual = [i]
        for j, char_correto in enumerate(correto, start=1):
            custo = 0 if char_previsto == char_correto else 1
            atual.append(
                min(anterior[j] + 1, atual[j - 1] + 1, anterior[j - 1] + custo)
            )
        anterior = atual

    distancia = anterior[-1]
    acertos = max(0, total - distancia)
    return acertos, total, acertos / total
