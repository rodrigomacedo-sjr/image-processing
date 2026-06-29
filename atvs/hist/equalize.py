import numpy as np
import cv2 as cv

def global_eq(img):
    # Converter para o espaco de cores HSV
    hsv_img = cv.cvtColor(img, cv.COLOR_BGR2HSV)
    h, s, v = cv.split(hsv_img) # [cite: 548]

    # Calcular o histograma (nk)
    hist, _ = np.histogram(v.flatten(), 256, [0, 256])
    
    # Numero total de pixels MN
    M, N = v.shape
    MN = M * N
    
    # Probabilidade (PDF) = nk / MN
    pr = hist / MN
    
    # Distribuicao Acumulada (CDF): S_k = (L-1) * sum(pr)
    L = 256
    sk = np.round((L - 1) * pr.cumsum()).astype(np.uint8)
    
    # Mapear os pixels do canal V com a nova funcao de transformacao
    v_eq = sk[v]
    
    # Mesclar de volta os canais
    hsv_img = cv.merge([h, s, v_eq])
    return cv.cvtColor(hsv_img, cv.COLOR_HSV2BGR)

def clahe_eq(img):
    """
    Equaliza o canal V usando o metodo CLAHE nativo do OpenCV.
    """
    hsv_img = cv.cvtColor(img, cv.COLOR_BGR2HSV)
    h, s, v = cv.split(hsv_img)
    
    # Criar o objeto CLAHE
    clahe = cv.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    v_eq = clahe.apply(v)
    
    hsv_img = cv.merge([h, s, v_eq])
    return cv.cvtColor(hsv_img, cv.COLOR_HSV2BGR)
