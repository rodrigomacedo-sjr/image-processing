import numpy as np

from passa_baixa import distancia_ao_centro


def rejeita_faixa_butterworth(shape, d0, largura, ordem):
    d = distancia_ao_centro(shape)
    eps = np.finfo(np.float32).eps
    denominador = np.maximum(np.abs(d**2 - d0**2), eps)
    termo = (d * largura) / denominador
    filtro = 1.0 / (1.0 + termo ** (2 * ordem))
    return np.clip(filtro, 0.0, 1.0).astype(np.float32)


def passa_faixa_butterworth(shape, d0, largura, ordem):
    return (1.0 - rejeita_faixa_butterworth(shape, d0, largura, ordem)).astype(
        np.float32
    )
