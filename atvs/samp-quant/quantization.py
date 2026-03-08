import numpy as np

def reduce_intensity_levels(img, num_levels):
    height, width = img.shape
    new_img = np.zeros((height, width), dtype=np.uint8)
    
    bin_size = 256 // num_levels

    new_img = (img // bin_size) * bin_size

    return new_img
