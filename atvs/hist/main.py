import cv2 as cv
from pathlib import Path
import matplotlib.pyplot as plt
import equalize

directory_path = Path("inputs")
Path("outputs").mkdir(exist_ok=True)

imgs = []

for file in directory_path.iterdir():
    if file.is_file() and file.suffix.lower() in ['.png', '.jpg', '.jpeg']:
        print(f"processing: {file.name}")
        img = cv.imread(str(file))
        imgs.append((file.stem, img))

for name, img in imgs:
    print(f"Equalizing {name}...")
    
    # Processa as duas equalizacoes
    eq_global = equalize.global_eq(img)
    eq_clahe = equalize.clahe_eq(img)

    # Salva as imagens finais
    cv.imwrite(f"outputs/{name}_global.png", eq_global)
    cv.imwrite(f"outputs/{name}_clahe.png", eq_clahe)
    
    # Extrai o canal V das 3 imagens
    v_orig = cv.split(cv.cvtColor(img, cv.COLOR_BGR2HSV))[2]
    v_glob = cv.split(cv.cvtColor(eq_global, cv.COLOR_BGR2HSV))[2]
    v_clah = cv.split(cv.cvtColor(eq_clahe, cv.COLOR_BGR2HSV))[2]

    # Plota os 3 histogramas
    plt.figure(figsize=(15, 5))
    
    plt.subplot(1, 3, 1)
    plt.title("Original")
    plt.hist(v_orig.ravel(), bins=256, range=[0, 256], color='gray')
    
    plt.subplot(1, 3, 2)
    plt.title("Equalização Global")
    plt.hist(v_glob.ravel(), bins=256, range=[0, 256], color='gray')
    
    plt.subplot(1, 3, 3)
    plt.title("Equalização CLAHE")
    plt.hist(v_clah.ravel(), bins=256, range=[0, 256], color='gray')

    plt.tight_layout()
    plt.savefig(f"outputs/{name}_histograms.png")
    plt.close()
