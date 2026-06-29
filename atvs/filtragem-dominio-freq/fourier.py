import cv2
import numpy as np


def normalizar_imagem(img):
    img_norm = cv2.normalize(img, None, 0, 255, cv2.NORM_MINMAX)
    return np.uint8(img_norm)


def calcular_dft(img):
    h, w = img.shape
    p = cv2.getOptimalDFTSize(h)
    q = cv2.getOptimalDFTSize(w)

    padded = np.zeros((p, q), dtype=np.float32)
    padded[:h, :w] = img.astype(np.float32)

    dft = cv2.dft(padded, flags=cv2.DFT_COMPLEX_OUTPUT)
    dft_shift = np.fft.fftshift(dft, axes=(0, 1))

    return dft_shift, (h, w)


def espectro(dft_shift):
    magnitude = cv2.magnitude(dft_shift[:, :, 0], dft_shift[:, :, 1])
    magnitude = np.log1p(magnitude)
    return normalizar_imagem(magnitude)


def aplicar_filtro(dft_shift, filtro):
    filtro = filtro.astype(np.float32)
    filtrado = np.zeros_like(dft_shift)
    filtrado[:, :, 0] = dft_shift[:, :, 0] * filtro
    filtrado[:, :, 1] = dft_shift[:, :, 1] * filtro
    return filtrado


def espectro_filtrado(dft_shift, filtro):
    filtrado = aplicar_filtro(dft_shift, filtro)
    return espectro(filtrado)


def reconstruir_imagem(dft_shift, filtro, tamanho_original):
    filtrado = aplicar_filtro(dft_shift, filtro)
    dft_ishift = np.fft.ifftshift(filtrado, axes=(0, 1))

    img_back = cv2.idft(dft_ishift, flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)

    h, w = tamanho_original
    img_back = img_back[:h, :w]
    return normalizar_imagem(img_back)
