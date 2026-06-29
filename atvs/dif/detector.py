import cv2 as cv
import numpy as np

def processar_mudancas(img_antes, img_depois):
    # A) Ajustar tamanho e escala
    h, w = img_antes.shape[:2]
    img_depois = cv.resize(img_depois, (w, h))

    # A) Converter para cinza
    antes_gray = cv.cvtColor(img_antes, cv.COLOR_BGR2GRAY)
    depois_gray = cv.cvtColor(img_depois, cv.COLOR_BGR2GRAY)

    # B) A diferença absoluta mostra exatamente os pixels que mudaram de valor
    diff_abs = cv.absdiff(antes_gray, depois_gray)

    # C e D) Criar treshhold de sensibilidade (limiar)
    _, mask = cv.threshold(diff_abs, 30, 255, cv.THRESH_BINARY)

    # D) Tirar ruídos da máscara
    kernel = np.ones((5, 5), np.uint8)
    mask = cv.morphologyEx(mask, cv.MORPH_OPEN, kernel)

    # E) Aplicar máscara para destacar mudanças

    # Converter de cinza pra colorido novamente
    img_destaque = cv.cvtColor(depois_gray, cv.COLOR_GRAY2BGR)
    
    # Criar uma imagem totalmente vermelha do mesmo tamanho
    red_layer = np.zeros_like(img_destaque)
    red_layer[:, :] = [0, 0, 255] # BGR (Vermelho)
    
    # Pegar o vermelho apenas onde a máscara é branca
    red_mask = cv.bitwise_and(red_layer, red_layer, mask=mask)
    
    # Somar o destaque vermelho na imagem original
    img_destaque = cv.addWeighted(img_destaque, 1, red_mask, 0.6, 0)
    
    return antes_gray, depois_gray, diff_abs, mask, img_destaque
