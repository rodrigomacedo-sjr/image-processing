import cv2 as cv
from pathlib import Path
import label

directory_path = Path("inputs")
imgs = []

for file in directory_path.iterdir():
    if file.is_file() and file.suffix.lower() in ['.png', '.jpg', '.jpeg']:
        print(f"processing: {file.name}")
        imgs.append(cv.imread(str(file), cv.IMREAD_GRAYSCALE))

i = 0
for img in imgs:
    grouped = label.gray_to_bw(img)
    colored = label.color_dfs(grouped)
    
    cv.imwrite(f"outputs/output{i}.png", colored)
    i += 1
