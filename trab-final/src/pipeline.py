import os
from pathlib import Path

import ajustes
import cv2
import numpy as np
import pytesseract
from utils import (
    abrir_imagem,
    calcular_iou,
    comparar_caracteres,
    desenhar_caixa,
    limpar_placa,
    salvar_imagem,
)


def _redimensionar(imagem):
    altura, largura = imagem.shape[:2]
    if largura <= ajustes.LARGURA_PROCESSAMENTO:
        return imagem.copy(), 1.0, 1.0

    nova_altura = int(altura * ajustes.LARGURA_PROCESSAMENTO / largura)
    menor = cv2.resize(imagem, (ajustes.LARGURA_PROCESSAMENTO, nova_altura))
    return menor, largura / ajustes.LARGURA_PROCESSAMENTO, altura / nova_altura


def _voltar_caixa_original(caixa, escala_x, escala_y):
    if not caixa:
        return None
    x, y, w, h = caixa
    return (
        int(x * escala_x),
        int(y * escala_y),
        int(w * escala_x),
        int(h * escala_y),
    )


def pre_processar(imagem):
    if len(imagem.shape) == 3:
        cinza = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
    else:
        cinza = imagem.copy()

    cinza = cv2.equalizeHist(cinza)
    return cv2.GaussianBlur(cinza, (5, 5), 0)


def _contar_componentes_texto(roi):
    # Conta regioes parecidas com letras/numeros dentro de uma placa candidata
    if roi is None or roi.size == 0 or roi.shape[0] < 10 or roi.shape[1] < 20:
        return 0

    # A candidata vira binaria: texto em branco, fundo escuro
    # Depois contamos manchas com tamanho parecido com letra/numero
    cinza = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    cinza = cv2.GaussianBlur(cinza, (3, 3), 0)
    _, binaria = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    total_rotulos, _, stats, _ = cv2.connectedComponentsWithStats(binaria, 8)
    altura, largura = binaria.shape
    total = 0

    for rotulo in range(1, total_rotulos):
        _, _, w, h, area = stats[rotulo]
        if h < altura * 0.25 or h > altura * 0.95:
            continue
        if w < largura * 0.01 or w > largura * 0.30:
            continue
        if area < altura * largura * 0.0015:
            continue
        total += 1

    return total


# Detecta a ROI da placa usando bordas e formato retangular
def detectar_placa(imagem, pre_processada):
    # Canny acha bordas, morfologia junta bordas, contornos viram candidatos
    bordas = cv2.Canny(pre_processada, ajustes.CANNY_BAIXO, ajustes.CANNY_ALTO)
    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT, (ajustes.KERNEL_LARGURA, ajustes.KERNEL_ALTURA)
    )
    fechada = cv2.morphologyEx(
        bordas, cv2.MORPH_CLOSE, kernel, iterations=ajustes.MORFOLOGIA_ITERACOES
    )
    contornos, _ = cv2.findContours(fechada, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    altura_img, largura_img = pre_processada.shape[:2]
    area_img = altura_img * largura_img
    melhor_caixa = None
    melhor_pontos = -1

    # Testa os maiores contornos primeiro, cada contorno vira uma caixa candidata
    for contorno in sorted(contornos, key=cv2.contourArea, reverse=True)[:40]:
        x, y, w, h = cv2.boundingRect(contorno)
        if h == 0:
            continue

        proporcao = w / h
        area_relativa = (w * h) / area_img
        if not (ajustes.PROPORCAO_MIN <= proporcao <= ajustes.PROPORCAO_MAX):
            continue
        if not (ajustes.AREA_MIN <= area_relativa <= ajustes.AREA_MAX):
            continue

        # A melhor placa deve ter bordas, tamanho bom e texto aparente
        roi_bordas = bordas[y : y + h, x : x + w]
        densidade = cv2.countNonZero(roi_bordas) / max(1, w * h)
        distancia_proporcao = abs(proporcao - ajustes.PROPORCAO_IDEAL)
        componentes = _contar_componentes_texto(imagem[y : y + h, x : x + w])
        distancia_componentes = abs(componentes - ajustes.COMPONENTES_ESPERADOS)
        # Mais pontos = candidato mais parecido com placa
        pontos = (
            densidade * 2
            + area_relativa * 5
            - distancia_proporcao * 0.05
            + min(componentes, 8) * ajustes.PESO_COMPONENTES
            - distancia_componentes * ajustes.PENALIDADE_COMPONENTES
        )
        if pontos > melhor_pontos:
            melhor_pontos = pontos
            melhor_caixa = (x, y, w, h)

    if not melhor_caixa:
        return None, None

    x, y, w, h = melhor_caixa
    return melhor_caixa, imagem[y : y + h, x : x + w]


def classificar_tipo_placa(roi_colorida):
    # Placa Mercosul costuma ter uma faixa azul no topo
    if roi_colorida is None or roi_colorida.size == 0:
        return "Indefinida"

    altura = roi_colorida.shape[0]
    faixa = roi_colorida[: max(1, int(altura * 0.28)), :]

    # HSV facilita procurar cor: H e o tom, S e saturacao, V e brilho
    hsv = cv2.cvtColor(faixa, cv2.COLOR_BGR2HSV)
    azul = cv2.inRange(hsv, (90, 40, 40), (135, 255, 255))
    proporcao_azul = cv2.countNonZero(azul) / max(1, azul.size)
    return "Mercosul" if proporcao_azul > 0.08 else "Antiga"


# Separa possiveis letras/numeros dentro da ROI da placa
def segmentar_caracteres(roi_colorida):
    # Binariza a placa e separa componentes conexos com tamanho parecido com caracteres
    if roi_colorida is None or roi_colorida.size == 0:
        return [], np.zeros((1, 1, 3), dtype=np.uint8)

    # Aqui a ROI vira binaria para separar caracteres do fundo da placa
    cinza = cv2.cvtColor(roi_colorida, cv2.COLOR_BGR2GRAY)
    cinza = cv2.GaussianBlur(cinza, (3, 3), 0)
    _, binaria = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    binaria = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, kernel)

    total_rotulos, rotulos, stats, _ = cv2.connectedComponentsWithStats(binaria, 8)
    altura, largura = binaria.shape
    candidatos = []

    # Cada rotulo é uma mancha branca, mantem so manchas com tamanho de caractere
    for rotulo in range(1, total_rotulos):
        x, y, w, h, area = stats[rotulo]
        if h < altura * 0.35 or h > altura * 0.95:
            continue
        if w < largura * 0.015 or w > largura * 0.22:
            continue
        if area < altura * largura * 0.003:
            continue
        candidatos.append((x, y, w, h, area, rotulo))

    # Ordem de leitura da placa, esquerda p/ direita
    candidatos = sorted(candidatos, key=lambda item: item[0])[:8]
    caracteres = [binaria[y : y + h, x : x + w] for x, y, w, h, _, _ in candidatos]
    imagem_rotulos = np.full((altura, largura, 3), 255, dtype=np.uint8)

    # Esta imagem colorida serve so para visualizar a segmentacao no output
    cores = [
        (255, 0, 0),
        (0, 180, 0),
        (0, 0, 255),
        (255, 180, 0),
        (180, 0, 255),
        (0, 180, 255),
        (120, 120, 0),
        (0, 120, 120),
    ]
    # Pinta cada componente com uma cor e desenha a caixa do caractere
    for indice, (x, y, w, h, _, rotulo) in enumerate(candidatos):
        cor = cores[indice]
        imagem_rotulos[rotulos == rotulo] = cor
        cv2.rectangle(imagem_rotulos, (x, y), (x + w, y + h), cor, 2)
        cv2.putText(
            imagem_rotulos,
            str(indice + 1),
            (x, max(12, y - 3)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            cor,
            1,
        )

    return caracteres, imagem_rotulos


def _preparar_para_ocr(imagem):
    # O Tesseract le melhor com imagem maior, em cinza e binarizada
    if len(imagem.shape) == 3:
        cinza = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
    else:
        cinza = imagem.copy()
    cinza = cv2.resize(cinza, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    _, binaria = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binaria


# Chama o Tesseract em uma imagem ja preparada para leitura
def _ocr(imagem, psm):
    # psm = Page Segmentation Mode: caractere unico, linha, palavra etc.
    if imagem.shape[0] < 3 or imagem.shape[1] < 3:
        return ""

    config = f"--psm {psm} -c tessedit_char_whitelist={ajustes.WHITELIST}"
    try:
        texto = pytesseract.image_to_string(imagem, config=config, timeout=8)
    except pytesseract.TesseractNotFoundError:
        raise SystemExit("Erro: instale o Tesseract com sudo apt install tesseract-ocr")
    except (pytesseract.TesseractError, RuntimeError):
        return ""
    texto = limpar_placa(texto)
    return texto[:8] if len(texto) > 8 else texto


def _pontuar_texto_placa(texto):
    # Prefere textos com 7 caracteres e formato parecido com placa brasileira
    texto = limpar_placa(texto)
    pontos = min(len(texto), 7) - abs(len(texto) - 7) * 3

    if len(texto) == 7:
        # Da pontos extras se o formato parece placa antiga ou Mercosul
        antiga = texto[:3].isalpha() and texto[3:].isdigit()
        mercosul = (
            texto[:3].isalpha()
            and texto[3].isdigit()
            and texto[4].isalpha()
            and texto[5:].isdigit()
        )
        if antiga or mercosul:
            pontos += 5

    return pontos


def _melhor_texto_placa(textos):
    # Junta tentativas do OCR e escolhe a que mais parece uma placa
    candidatos = []
    for texto in textos:
        texto = limpar_placa(texto)
        if not texto:
            continue
        candidatos.append(texto)
        # Se o OCR trouxe sobra, testa tambem pedacos com 7 caracteres
        if len(texto) > 7:
            candidatos.append(texto[:7])
            candidatos.append(texto[-7:])

    if not candidatos:
        return ""
    return max(candidatos, key=_pontuar_texto_placa)[:7]


def reconhecer_placa(roi_colorida, caracteres):
    # Tenta ler caracteres separados e tambem a placa inteira como apoio
    if roi_colorida is None or roi_colorida.size == 0:
        return ""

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


def avaliar_resultado(caixa_prevista, caixa_real, placa_prevista, placa_real):
    # IoU mede a sobreposicao entre a caixa prevista e a caixa manual
    iou = calcular_iou(caixa_prevista, caixa_real)
    acertos, total, acuracia_caractere = comparar_caracteres(placa_prevista, placa_real)
    return {
        "iou": iou,
        "acerto_roi": iou >= 0.5,
        "acertos_caracteres": acertos,
        "total_caracteres": total,
        "acuracia_caractere": acuracia_caractere,
        "acerto_placa": bool(limpar_placa(placa_real))
        and limpar_placa(placa_prevista) == limpar_placa(placa_real),
    }


def _letra_tipo(tipo):
    if tipo == "Mercosul":
        return "M"
    if tipo == "Antiga":
        return "A"
    return "I"


def _salvar_deteccao(
    nome, original, caixa_real, caixa_prevista, placa_real, placa_prevista, tipo, iou
):
    base = Path(nome).stem
    imagem = desenhar_caixa(original, caixa_real, (255, 0, 0))
    imagem = desenhar_caixa(imagem, caixa_prevista, (0, 255, 0))
    previsto = placa_prevista or "-"
    texto = (
        f"real={limpar_placa(placa_real)}  prev={previsto}  "
        f"IoU={iou:.2f}  tipo={_letra_tipo(tipo)}"
    )
    cv2.rectangle(imagem, (0, 0), (min(imagem.shape[1], 900), 34), (0, 0, 0), -1)
    cv2.putText(
        imagem, texto, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2
    )
    salvar_imagem(f"{ajustes.PASTA_SAIDA}/deteccoes/{base}_deteccao.png", imagem)


def _salvar_etapas(
    nome,
    original,
    pre_processada,
    roi,
    rotulos,
    caixa_prevista,
    caixa_real,
    placa_real,
    placa_prevista,
    tipo,
    iou,
):
    base = Path(nome).stem
    salvar_imagem(
        f"{ajustes.PASTA_SAIDA}/exemplo_pipeline/{base}_1_original.png", original
    )
    salvar_imagem(
        f"{ajustes.PASTA_SAIDA}/exemplo_pipeline/{base}_2_pre_processada.png",
        pre_processada,
    )
    if roi is not None and roi.size > 0:
        salvar_imagem(f"{ajustes.PASTA_SAIDA}/exemplo_pipeline/{base}_3_roi.png", roi)
    salvar_imagem(
        f"{ajustes.PASTA_SAIDA}/exemplo_pipeline/{base}_4_caracteres.png", rotulos
    )

    # Ultima etapa: mesma visualizacao da pasta deteccoes, mas junto do exemplo
    final = desenhar_caixa(original, caixa_real, (255, 0, 0))
    final = desenhar_caixa(final, caixa_prevista, (0, 255, 0))
    previsto = placa_prevista or "-"
    texto = (
        f"real={limpar_placa(placa_real)}  prev={previsto}  "
        f"IoU={iou:.2f}  tipo={_letra_tipo(tipo)}"
    )
    cv2.rectangle(final, (0, 0), (min(final.shape[1], 900), 34), (0, 0, 0), -1)
    cv2.putText(
        final, texto, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2
    )
    salvar_imagem(
        f"{ajustes.PASTA_SAIDA}/exemplo_pipeline/{base}_5_deteccao.png", final
    )


# Abrir, detectar, classificar, segmentar, ler e avaliar
def processar_imagem(caminho, caixa_real, placa_real, salvar_etapas=False):
    original = abrir_imagem(caminho)

    # Detecta em uma versao menor, mas depois volta a caixa para a escala original
    imagem, escala_x, escala_y = _redimensionar(original)
    pre_processada = pre_processar(imagem)
    caixa_menor, roi_menor = detectar_placa(imagem, pre_processada)
    caixa_prevista = _voltar_caixa_original(caixa_menor, escala_x, escala_y)

    # Usa a ROI da imagem original para preservar mais detalhe no OCR
    if caixa_prevista:
        x, y, w, h = caixa_prevista
        roi = original[y : y + h, x : x + w]
    else:
        roi = roi_menor

    # Depois que a ROI existe, as etapas seguintes trabalham so nela
    tipo = classificar_tipo_placa(roi)
    caracteres, rotulos = segmentar_caracteres(roi)
    placa_prevista = reconhecer_placa(roi, caracteres)
    metricas = avaliar_resultado(caixa_prevista, caixa_real, placa_prevista, placa_real)

    # Salva imagens de conferencia para a pasta outputs
    _salvar_deteccao(
        caminho,
        original,
        caixa_real,
        caixa_prevista,
        placa_real,
        placa_prevista,
        tipo,
        metricas["iou"],
    )

    if salvar_etapas:
        _salvar_etapas(
            caminho,
            original,
            pre_processada,
            roi,
            rotulos,
            caixa_prevista,
            caixa_real,
            placa_real,
            placa_prevista,
            tipo,
            metricas["iou"],
        )

    # Esse dicionario vira uma linha no CSV final
    return {
        "image_path": os.path.basename(caminho),
        "placa_real": limpar_placa(placa_real),
        "placa_prevista": placa_prevista,
        "tipo": tipo,
        **metricas,
    }
