import numpy as np
import cv2 as cv
from utils import get_random_color, reduce_spatial_resolution

def gray_to_bw(img):
    img = reduce_spatial_resolution(img, 2)
    img = cv.medianBlur(img, 5)
    
    _, new_img = cv.threshold(img, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU)
    return new_img

def color_dfs(img):
    if len(img.shape) == 2:
        img = cv.cvtColor(img, cv.COLOR_GRAY2BGR)
    
    h, w = img.shape[:2]
    visited = np.zeros((h, w), dtype=bool)
    
    for i in range(h):
        for j in range(w):
            if not visited[i, j] and not np.all(img[i, j] == 0):
                
                current_color = get_random_color()
                stack = [(i, j)]
                
                while stack:
                    y, x = stack.pop()
                    
                    if x < 0 or x >= w or y < 0 or y >= h or visited[y, x]:
                        continue
                        
                    if np.all(img[y, x] == 0):
                        visited[y, x] = True
                        continue
                        
                    visited[y, x] = True
                    img[y, x] = current_color
                    
                    for dy in range(-1, 2):
                        for dx in range(-1, 2):
                            if dy == 0 and dx == 0: continue
                            ny, nx = y + dy, x + dx
                            
                            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                                stack.append((ny, nx))
                                
    return img
