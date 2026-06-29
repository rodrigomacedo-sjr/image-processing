import cv2 as cv
from pathlib import Path
import detector

# Configuração de pastas
Path("outputs").mkdir(exist_ok=True)

# Carregar imagens
img_antes = cv.imread("inputs/antes.png")
img_depois = cv.imread("inputs/depois.png")

if img_antes is None or img_depois is None:
    print("Erro: Coloque as imagens 'antes.jpg' e 'depois.jpg' na pasta 'inputs'.")
else:
    print("Processando imagens...")
    
    # Processa imagens
    (antes_gray, depois_gray, diff, 
     mask, destaque) = detector.processar_mudancas(img_antes, img_depois)

    # Salva as 5 imagens resultantes
    cv.imwrite("outputs/1_Imagem_Original.png", antes_gray)
    cv.imwrite("outputs/2_Imagem_Modificada.png", depois_gray)
    cv.imwrite("outputs/3_Diferencas_Detectadas.png", diff)
    cv.imwrite("outputs/4_Mascara_Binaria.png", mask)
    cv.imwrite("outputs/5_Areas_Alteradas_Destacadas.png", destaque)
    
    print("Sucesso! Verifique a pasta 'outputs'.")
