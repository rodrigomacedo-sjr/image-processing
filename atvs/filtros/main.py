import cv2
import numpy as np
import os
import glob
from filtros import add_noise, apply_spatial_filter, get_gaussian_kernel

def main():
    os.makedirs('outputs', exist_ok=True)
    
    # Busca todas as imagens com qualquer extensão na pasta inputs
    image_paths = glob.glob('inputs/*.*')
    
    if not image_paths:
        print("Nenhuma imagem encontrada na pasta 'inputs'.")
        return

    kernel_media = np.ones((3, 3)) / 9.0
    kernel_gauss = get_gaussian_kernel(3, sigma=1.0)

    for img_path in image_paths:
        img_name = os.path.basename(img_path).split('.')[0]
        print(f"Processando {img_name}...")
        
        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            print(f"Erro ao ler {img_path}. Pulando...")
            continue

        # Trava de segurança para evitar lentidão excessiva
        h, w = img.shape
        if h > 512 or w > 512:
            scale = 512 / max(h, w)
            img = cv2.resize(img, (int(w * scale), int(h * scale)))

        # 1. Salvar Imagem Base e Gerar Ruídos
        cv2.imwrite(f'outputs/{img_name}_0_Original.png', img)
        
        img_sp = add_noise(img, noise_type='sp', prob=0.05)
        cv2.imwrite(f'outputs/{img_name}_1_Ruido_SP.png', img_sp)
        
        img_gauss = add_noise(img, noise_type='gaussiano', std=30)
        cv2.imwrite(f'outputs/{img_name}_2_Ruido_Gaussiano.png', img_gauss)

        # 2. Aplicar Filtros Lineares (no ruído Gaussiano)
        print(f"  - Aplicando Média em {img_name}...")
        res_media = apply_spatial_filter(img_gauss, 3, filter_type='media', kernel=kernel_media, pad_mode='zeros')
        cv2.imwrite(f'outputs/{img_name}_3_Filtro_Media_Gaussiano.png', res_media)

        print(f"  - Aplicando Gaussiano em {img_name}...")
        res_gauss = apply_spatial_filter(img_gauss, 3, filter_type='gaussiano', kernel=kernel_gauss, pad_mode='replicate')
        cv2.imwrite(f'outputs/{img_name}_4_Filtro_Gaussiano_Gaussiano.png', res_gauss)

        # 3. Aplicar Filtros Não-Lineares (no ruído Sal e Pimenta)
        print(f"  - Aplicando Mediana em {img_name}...")
        res_mediana = apply_spatial_filter(img_sp, 3, filter_type='mediana', pad_mode='replicate')
        cv2.imwrite(f'outputs/{img_name}_5_Filtro_Mediana_SP.png', res_mediana)

        print(f"  - Aplicando Moda em {img_name}...")
        res_moda = apply_spatial_filter(img_sp, 3, filter_type='moda', pad_mode='replicate')
        cv2.imwrite(f'outputs/{img_name}_6_Filtro_Moda_SP.png', res_moda)

        # 4. Aplicar Filtros Adaptativos
        print(f"  - Aplicando Média com Limiar em {img_name}...")
        res_media_limiar = apply_spatial_filter(img_gauss, 3, filter_type='media_limiar', threshold=20, pad_mode='zeros')
        cv2.imwrite(f'outputs/{img_name}_7_Filtro_MediaLimiar_Gaussiano.png', res_media_limiar)

        print(f"  - Aplicando Média dos K Vizinhos em {img_name}...")
        res_media_k = apply_spatial_filter(img, 3, filter_type='media_k_vizinhos', k=5, pad_mode='replicate')
        cv2.imwrite(f'outputs/{img_name}_8_Filtro_MediaK_Original.png', res_media_k)

    print("\nProcessamento concluído com sucesso! Verifique a pasta 'outputs/'.")

if __name__ == "__main__":
    main()
