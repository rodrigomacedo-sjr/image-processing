import numpy as np

from passa_baixa import (
    passa_baixa_butterworth,
    passa_baixa_gaussiano,
    passa_baixa_ideal,
)


def passa_alta_ideal(shape, d0):
    return 1.0 - passa_baixa_ideal(shape, d0)


def passa_alta_butterworth(shape, d0, ordem):
    return (1.0 - passa_baixa_butterworth(shape, d0, ordem)).astype(np.float32)


def passa_alta_gaussiano(shape, d0):
    return (1.0 - passa_baixa_gaussiano(shape, d0)).astype(np.float32)
