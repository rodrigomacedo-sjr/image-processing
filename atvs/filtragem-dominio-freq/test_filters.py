import numpy as np

from passa_baixa import passa_baixa_ideal, passa_baixa_butterworth, passa_baixa_gaussiano
from passa_alta import passa_alta_ideal, passa_alta_butterworth, passa_alta_gaussiano
from passa_faixa import rejeita_faixa_butterworth, passa_faixa_butterworth
from notch import notch_rejeita_ideal
from fourier import calcular_dft, reconstruir_imagem


def test_filtros_basicos_tem_mesmo_tamanho_e_valores_validos():
    shape = (20, 30)
    filtros = [
        passa_baixa_ideal(shape, 5),
        passa_baixa_butterworth(shape, 5, 2),
        passa_baixa_gaussiano(shape, 5),
        passa_alta_ideal(shape, 5),
        passa_alta_butterworth(shape, 5, 2),
        passa_alta_gaussiano(shape, 5),
        rejeita_faixa_butterworth(shape, 8, 4, 2),
        passa_faixa_butterworth(shape, 8, 4, 2),
        notch_rejeita_ideal(shape, [(4, 3)], 2),
    ]

    for filtro in filtros:
        assert filtro.shape == shape
        assert filtro.min() >= 0
        assert filtro.max() <= 1


def test_passa_baixa_e_passa_alta_tem_comportamento_no_centro():
    shape = (21, 21)
    cy, cx = shape[0] // 2, shape[1] // 2

    low = passa_baixa_ideal(shape, 4)
    high = passa_alta_ideal(shape, 4)

    assert low[cy, cx] == 1
    assert high[cy, cx] == 0


def test_dft_e_reconstrucao_preservam_tamanho():
    img = np.zeros((16, 18), dtype=np.uint8)
    img[4:10, 5:12] = 200

    dft, tamanho_original = calcular_dft(img)
    filtro = np.ones(dft.shape[:2], dtype=np.float32)
    reconstruida = reconstruir_imagem(dft, filtro, tamanho_original)

    assert reconstruida.shape == img.shape
    assert reconstruida.dtype == np.uint8


if __name__ == "__main__":
    test_filtros_basicos_tem_mesmo_tamanho_e_valores_validos()
    test_passa_baixa_e_passa_alta_tem_comportamento_no_centro()
    test_dft_e_reconstrucao_preservam_tamanho()
    print("Testes passaram.")
