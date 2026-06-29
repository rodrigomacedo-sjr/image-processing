from random import randint
import numpy as np

def get_random_color():
    r = randint(1, 254)
    g = randint(1, 254)
    b = randint(1, 254)
    return [r, g, b]

def reduce_spatial_resolution(img, block_size):
    height, width = img.shape
    
    new_height = height // block_size
    new_width = width // block_size
    
    new_img = np.zeros((new_height, new_width), dtype=np.float32)
    
    for i in range(new_height):
        for j in range(new_width):
            row_start = i * block_size
            row_end = row_start + block_size
            
            col_start = j * block_size
            col_end = col_start + block_size
            
            sub_block = img[row_start:row_end, col_start:col_end]
            sub_block_average = np.mean(sub_block)
            
            new_img[i, j] = sub_block_average
            
    return new_img.astype(np.uint8)
