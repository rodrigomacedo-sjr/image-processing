import numpy as np
import random
from scipy import stats

def add_noise(image, noise_type='sp', prob=0.05, mean=0, std=25):
    """Gera ruído Gaussiano ou Sal e Pimenta."""
    noisy = np.copy(image)
    if noise_type == 'sp':
        # Ruído Sal e Pimenta
        h, w = noisy.shape[:2]
        for i in range(h):
            for j in range(w):
                rdn = random.random()
                if rdn < prob / 2:
                    noisy[i, j] = 0
                elif rdn < prob:
                    noisy[i, j] = 255
    elif noise_type == 'gaussiano':
        # Ruído Gaussiano
        gauss = np.random.normal(mean, std, noisy.shape)
        noisy = np.clip(noisy + gauss, 0, 255).astype(np.uint8)
    return noisy

def pad_image(image, pad_size, mode='zeros'):
    """Aplica padding com zeros ou replicação de pixels."""
    if mode == 'zeros':
        return np.pad(image, pad_width=pad_size, mode='constant', constant_values=0)
    elif mode == 'replicate':
        return np.pad(image, pad_width=pad_size, mode='edge')
    return image

def apply_spatial_filter(image, kernel_size, filter_type='media', kernel=None, threshold=20, k=5, pad_mode='zeros'):
    """
    Realiza o cálculo da convolução manual ou aplica filtros não lineares[cite: 5, 8].
    """
    pad_size = kernel_size // 2
    padded_img = pad_image(image, pad_size, mode=pad_mode)
    output = np.zeros_like(image, dtype=np.float64)
    
    h, w = image.shape
    
    for i in range(h):
        for j in range(w):
            # Extrai a vizinhança (n x n)
            window = padded_img[i:i+kernel_size, j:j+kernel_size]
            
            if filter_type in ['media', 'gaussiano']:
                # Convolução com máscara genérica [cite: 6]
                output[i, j] = np.sum(window * kernel)
                
            elif filter_type == 'mediana':
                output[i, j] = np.median(window)
                
            elif filter_type == 'moda':
                mode_val, _ = stats.mode(window.flatten(), keepdims=False)
                output[i, j] = mode_val
                
            elif filter_type == 'media_limiar':
                mean_val = np.mean(window)
                if abs(image[i, j] - mean_val) > threshold:
                    output[i, j] = mean_val
                else:
                    output[i, j] = image[i, j]
                    
            elif filter_type == 'media_k_vizinhos':
                center_val = image[i, j]
                flat_window = window.flatten()
                # Ordena pelos valores mais próximos em amplitude
                sorted_idx = np.argsort(np.abs(flat_window - center_val))
                closest_k = flat_window[sorted_idx[:k]]
                output[i, j] = np.mean(closest_k)

    return np.clip(output, 0, 255).astype(np.uint8)

def get_gaussian_kernel(size, sigma=1.0):
    """Gera um kernel gaussiano genérico."""
    ax = np.linspace(-(size - 1) / 2., (size - 1) / 2., size)
    xx, yy = np.meshgrid(ax, ax)
    kernel = np.exp(-0.5 * (np.square(xx) + np.square(yy)) / np.square(sigma))
    return kernel / np.sum(kernel)
