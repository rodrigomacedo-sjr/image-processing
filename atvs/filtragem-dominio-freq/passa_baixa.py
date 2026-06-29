import numpy as np


def distancia_ao_centro(shape):
    linhas, colunas = shape
    y, x = np.indices((linhas, colunas))
    cy = linhas // 2
    cx = colunas // 2
    return np.sqrt((x - cx) ** 2 + (y - cy) ** 2)


def passa_baixa_ideal(shape, d0):
    d = distancia_ao_centro(shape)
    return (d <= d0).astype(np.float32)


def passa_baixa_butterworth(shape, d0, ordem):
    d = distancia_ao_centro(shape)
    filtro = 1.0 / (1.0 + (d / d0) ** (2 * ordem))
    return filtro.astype(np.float32)


def passa_baixa_gaussiano(shape, d0):
    d = distancia_ao_centro(shape)
    filtro = np.exp(-(d**2) / (2 * (d0**2)))
    return filtro.astype(np.float32)
