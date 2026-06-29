import glob
import os
import zipfile

import cv2
import numpy as np

from fourier import aplicar_filtro, calcular_dft, espectro, reconstruir_imagem
from notch import notch_rejeita_butterworth
from passa_alta import passa_alta_gaussiano
from passa_baixa import passa_baixa_gaussiano
from passa_faixa import rejeita_faixa_butterworth


OUTPUT_DIR = "outputs"
ZIP_NAME = "AT6_RodrigoJunior.zip"

CONFIGS = {
    "figura1.tif": {"tipo": "passa_baixa", "d0": 70},
    "figura2.tif": {"tipo": "auto_notch", "raio": 8, "ordem": 2, "max_picos": 8},
    "figura3.tif": {"tipo": "auto_notch", "raio": 8, "ordem": 2, "max_picos": 8},
    "figura4.tif": {"tipo": "auto_notch", "raio": 9, "ordem": 2, "max_picos": 10},
    "figura5.tif": {"tipo": "auto_notch", "raio": 10, "ordem": 2, "max_picos": 10},
    "figura6.tif": {"tipo": "passa_alta", "d0": 18},
    "figura7.tif": {"tipo": "rejeita_faixa", "d0": 42, "largura": 16, "ordem": 2},
    "figura8.tif": {"tipo": "auto_notch", "raio": 14, "ordem": 2, "max_picos": 14},
}


def salvar_imagem(caminho, img):
    if not cv2.imwrite(caminho, img):
        raise RuntimeError(f"Nao foi possivel salvar {caminho}")


def detectar_offsets_notch(dft_shift, max_picos):
    mag = cv2.magnitude(dft_shift[:, :, 0], dft_shift[:, :, 1])
    mag_log = np.log1p(mag)
    linhas, colunas = mag_log.shape
    cy = linhas // 2
    cx = colunas // 2

    y, x = np.indices(mag_log.shape)
    distancia_centro = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    mascara = distancia_centro > min(linhas, colunas) * 0.08

    valores = mag_log[mascara]
    if valores.size == 0:
        return []

    limite = np.percentile(valores, 99.85)
    candidatos = (mag_log >= limite) & mascara
    dilatado = cv2.dilate(mag_log, np.ones((7, 7), dtype=np.uint8))
    picos = candidatos & (mag_log >= dilatado)

    coords = np.argwhere(picos)
    coords = sorted(coords, key=lambda p: mag_log[p[0], p[1]], reverse=True)

    offsets = []
    usados = set()
    for y0, x0 in coords:
        dy = int(y0 - cy)
        dx = int(x0 - cx)
        if dy == 0 and dx == 0:
            continue

        chave = tuple(sorted(((dy, dx), (-dy, -dx))))
        if chave in usados:
            continue

        offsets.append((dy, dx))
        usados.add(chave)
        if len(offsets) >= max_picos:
            break

    return offsets


def criar_filtro(nome, dft_shift):
    config = CONFIGS.get(nome, {"tipo": "passa_baixa", "d0": 60})
    shape = dft_shift.shape[:2]
    tipo = config["tipo"]

    if tipo == "passa_baixa":
        return passa_baixa_gaussiano(shape, config["d0"])

    if tipo == "passa_alta":
        return passa_alta_gaussiano(shape, config["d0"])

    if tipo == "rejeita_faixa":
        return rejeita_faixa_butterworth(
            shape, config["d0"], config["largura"], config["ordem"]
        )

    if tipo == "auto_notch":
        offsets = detectar_offsets_notch(dft_shift, config["max_picos"])
        if not offsets:
            return np.ones(shape, dtype=np.float32)
        return notch_rejeita_butterworth(
            shape, offsets, config["raio"], config["ordem"]
        )

    raise ValueError(f"Tipo de filtro desconhecido: {tipo}")


def processar_imagem(caminho):
    nome = os.path.basename(caminho)
    base = os.path.splitext(nome)[0]
    img = cv2.imread(caminho, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise RuntimeError(f"Nao foi possivel carregar {caminho}")

    dft_shift, tamanho_original = calcular_dft(img)
    espectro_completo = espectro(dft_shift)
    filtro = criar_filtro(nome, dft_shift)
    dft_filtrado = aplicar_filtro(dft_shift, filtro)
    espectro_saida = espectro(dft_filtrado)
    reconstruida = reconstruir_imagem(dft_shift, filtro, tamanho_original)

    salvar_imagem(os.path.join(OUTPUT_DIR, f"{base}_1_original.png"), img)
    salvar_imagem(
        os.path.join(OUTPUT_DIR, f"{base}_2_espectro.png"),
        espectro_completo,
    )
    salvar_imagem(
        os.path.join(OUTPUT_DIR, f"{base}_3_espectro_filtrado.png"),
        espectro_saida,
    )
    salvar_imagem(
        os.path.join(OUTPUT_DIR, f"{base}_4_reconstruida.png"),
        reconstruida,
    )

    print(f"{nome}: processada")


def gerar_extra(caminho):
    img = cv2.imread(caminho, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise RuntimeError(f"Nao foi possivel carregar {caminho}")

    dft_shift, tamanho_original = calcular_dft(img)
    linhas, colunas = dft_shift.shape[:2]
    cy = linhas // 2
    cx = colunas // 2
    ruido = dft_shift.copy()

    for dy, dx in [(-70, 55), (70, -55)]:
        y = cy + dy
        x = cx + dx
        ruido[y - 2 : y + 3, x - 2 : x + 3, :] *= 40

    filtro_sem_corte = np.ones((linhas, colunas), dtype=np.float32)
    img_ruidosa = reconstruir_imagem(ruido, filtro_sem_corte, tamanho_original)
    salvar_imagem(os.path.join(OUTPUT_DIR, "extra_1_original.png"), img)
    salvar_imagem(
        os.path.join(OUTPUT_DIR, "extra_2_espectro_com_ruido.png"),
        espectro(ruido),
    )
    salvar_imagem(
        os.path.join(OUTPUT_DIR, "extra_3_reconstruida_com_ruido.png"),
        img_ruidosa,
    )
    print("Extra: ruido artificial no espectro gerado")


def criar_zip():
    ignorar = {ZIP_NAME}
    with zipfile.ZipFile(ZIP_NAME, "w", zipfile.ZIP_DEFLATED) as zipf:
        for raiz, dirs, arquivos in os.walk("."):
            dirs[:] = [
                d
                for d in dirs
                if d not in {"__pycache__", ".git", "venv"} and not d.startswith(".")
            ]
            for arquivo in arquivos:
                caminho = os.path.join(raiz, arquivo)
                arcname = os.path.normpath(caminho).lstrip("./")
                if arcname in ignorar or arcname.endswith(".pyc"):
                    continue
                zipf.write(caminho, arcname)
    print(f"Zip criado: {ZIP_NAME}")


def main():
    if hasattr(cv2, "setLogLevel"):
        cv2.setLogLevel(0)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    imagens = sorted(glob.glob("figura*.tif"))
    if not imagens:
        raise RuntimeError("Nenhuma imagem figura*.tif encontrada")

    for caminho in imagens:
        processar_imagem(caminho)

    gerar_extra("figura1.tif")
    criar_zip()


if __name__ == "__main__":
    main()
