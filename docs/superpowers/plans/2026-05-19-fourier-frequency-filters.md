# AT6 Fourier Frequency Filters Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the AT6 Fourier filtering assignment with simple Python/OpenCV code and generate the required outputs and zip.

**Architecture:** The activity lives in `atvs/filtragem-dominio-freq`. `main.py` coordinates reading images, choosing filters, saving outputs, and creating the extra result. Fourier helper code stays in `fourier.py`, while each filter type stays in its own small file.

**Tech Stack:** Python, OpenCV (`cv2.dft`, `cv2.idft`), NumPy, standard library (`glob`, `os`, `zipfile`).

---

## File Structure

- Create `atvs/filtragem-dominio-freq/fourier.py`: DFT, IDFT, spectrum visualization and filter application.
- Create `atvs/filtragem-dominio-freq/passa_baixa.py`: ideal, Butterworth and Gaussian low-pass formulas.
- Create `atvs/filtragem-dominio-freq/passa_alta.py`: ideal, Butterworth and Gaussian high-pass formulas.
- Create `atvs/filtragem-dominio-freq/passa_faixa.py`: Butterworth band-reject and band-pass formulas.
- Create `atvs/filtragem-dominio-freq/notch.py`: notch reject filters centered at selected frequency offsets.
- Create `atvs/filtragem-dominio-freq/test_filters.py`: small assertion tests for formulas and reconstruction shape.
- Create `atvs/filtragem-dominio-freq/main.py`: full assignment runner.
- Create `atvs/filtragem-dominio-freq/README.md`: basic explanation and how to run.
- Create outputs in `atvs/filtragem-dominio-freq/outputs/`.
- Create zip `atvs/filtragem-dominio-freq/AT6_RodrigoJunior.zip`.

### Task 1: Failing Formula Tests

**Files:**
- Create: `atvs/filtragem-dominio-freq/test_filters.py`

- [ ] **Step 1: Write failing tests**

```python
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
```

- [ ] **Step 2: Run tests and verify they fail**

Run: `python3 test_filters.py`

Expected: fail with import errors because implementation files do not exist yet.

### Task 2: Fourier Helpers

**Files:**
- Create: `atvs/filtragem-dominio-freq/fourier.py`

- [ ] **Step 1: Implement helpers**

Create functions:
- `calcular_dft(img)`: convert to float32, pad to optimal size, call `cv2.dft`, return shifted DFT and original size.
- `espectro(dft)`: calculate `cv2.magnitude`, `np.log1p`, normalize to 0-255.
- `reconstruir_imagem(dft_shift, filtro, tamanho_original)`: multiply both channels by filter, inverse shift, call `cv2.idft`, crop original size, normalize to 0-255.
- `espectro_filtrado(dft_shift, filtro)`: multiply DFT by filter and return visual spectrum.

- [ ] **Step 2: Run tests**

Run: `python3 test_filters.py`

Expected: still fail because filter files are missing.

### Task 3: Filter Formula Files

**Files:**
- Create: `atvs/filtragem-dominio-freq/passa_baixa.py`
- Create: `atvs/filtragem-dominio-freq/passa_alta.py`
- Create: `atvs/filtragem-dominio-freq/passa_faixa.py`
- Create: `atvs/filtragem-dominio-freq/notch.py`

- [ ] **Step 1: Implement distance helper in each file or locally**

Use `y, x = np.indices(shape)`, center `cy = rows / 2`, `cx = cols / 2`, and `D = sqrt((x - cx)^2 + (y - cy)^2)`.

- [ ] **Step 2: Implement formulas**

Implement:
- low-pass ideal: `1 if D <= D0 else 0`.
- low-pass Butterworth: `1 / (1 + (D / D0) ** (2 * n))`.
- low-pass Gaussian: `exp(-(D ** 2) / (2 * D0 ** 2))`.
- high-pass filters as the complement or direct formulas from the slides.
- band-reject Butterworth: `1 / (1 + ((D * W) / (D ** 2 - D0 ** 2)) ** (2 * n))`, with small epsilon to avoid division by zero.
- band-pass Butterworth: `1 - rejeita_faixa_butterworth(...)`.
- notch ideal: zero circular regions at `(center +/- offset)`.
- notch Butterworth/Gaussian: optional helper functions for smoother notches.

- [ ] **Step 3: Run tests**

Run: `python3 test_filters.py`

Expected: all tests pass.

### Task 4: Main Runner And Outputs

**Files:**
- Create: `atvs/filtragem-dominio-freq/main.py`

- [ ] **Step 1: Implement runner**

Use simple code:
- create `outputs`;
- loop over `figura*.tif`;
- read grayscale;
- save original;
- calculate DFT and spectrum;
- choose filter config by image name;
- save complete spectrum;
- save filtered spectrum;
- save reconstructed image.

- [ ] **Step 2: Add practical per-image filters**

Start with mostly notch filters for periodic noise and a notch config for `figura8.tif`. Keep parameters in one dictionary named `CONFIGS`, so adjustment is easy after inspecting first outputs.

- [ ] **Step 3: Add extra**

Use one image, add two symmetric bright points to its shifted DFT, reconstruct, and save `extra_*` outputs.

- [ ] **Step 4: Run main**

Run: `python3 main.py`

Expected: `outputs/` contains original, complete spectrum, filtered spectrum and reconstructed image for each figure, plus extra files.

### Task 5: README And Zip

**Files:**
- Create: `atvs/filtragem-dominio-freq/README.md`
- Create: `atvs/filtragem-dominio-freq/AT6_RodrigoJunior.zip`

- [ ] **Step 1: Write README**

Include:
- short explanation of DFT;
- short explanation of each filter;
- how to run `python3 main.py`;
- where outputs are saved.

- [ ] **Step 2: Create zip**

Run from `atvs/filtragem-dominio-freq`:

```bash
zip -r AT6_RodrigoJunior.zip . -x "venv/*" "__pycache__/*"
```

- [ ] **Step 3: Final verification**

Run:

```bash
python3 test_filters.py
python3 main.py
test -f AT6_RodrigoJunior.zip
```

Expected: tests pass, main completes, zip exists.

