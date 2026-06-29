import numpy as np


def notch_rejeita_ideal(shape, offsets, raio):
    linhas, colunas = shape
    y, x = np.indices((linhas, colunas))
    cy = linhas // 2
    cx = colunas // 2
    filtro = np.ones(shape, dtype=np.float32)

    for dy, dx in offsets:
        d1 = np.sqrt((x - (cx + dx)) ** 2 + (y - (cy + dy)) ** 2)
        d2 = np.sqrt((x - (cx - dx)) ** 2 + (y - (cy - dy)) ** 2)
        filtro[(d1 <= raio) | (d2 <= raio)] = 0.0

    return filtro


def notch_rejeita_butterworth(shape, offsets, raio, ordem):
    linhas, colunas = shape
    y, x = np.indices((linhas, colunas))
    cy = linhas // 2
    cx = colunas // 2
    filtro = np.ones(shape, dtype=np.float32)
    eps = np.finfo(np.float32).eps

    for dy, dx in offsets:
        d1 = np.sqrt((x - (cx + dx)) ** 2 + (y - (cy + dy)) ** 2)
        d2 = np.sqrt((x - (cx - dx)) ** 2 + (y - (cy - dy)) ** 2)
        h1 = 1.0 / (1.0 + (raio / np.maximum(d1, eps)) ** (2 * ordem))
        h2 = 1.0 / (1.0 + (raio / np.maximum(d2, eps)) ** (2 * ordem))
        filtro *= h1 * h2

    return np.clip(filtro, 0.0, 1.0).astype(np.float32)


def notch_rejeita_gaussiano(shape, offsets, raio):
    linhas, colunas = shape
    y, x = np.indices((linhas, colunas))
    cy = linhas // 2
    cx = colunas // 2
    filtro = np.ones(shape, dtype=np.float32)

    for dy, dx in offsets:
        d1 = np.sqrt((x - (cx + dx)) ** 2 + (y - (cy + dy)) ** 2)
        d2 = np.sqrt((x - (cx - dx)) ** 2 + (y - (cy - dy)) ** 2)
        h = 1.0 - np.exp(-((d1 * d2) ** 2) / (2 * (raio**2)))
        filtro *= h

    return np.clip(filtro, 0.0, 1.0).astype(np.float32)
