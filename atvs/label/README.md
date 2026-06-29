DFS iterativo para não dar problema de recursão

o segredo é a `gray_to_bw`
`img = reduce_spatial_resolution(img, 2)`
    diminui o tamanho da imagem se não o dfs demora demais
    ajuda a diminuir o ruído pq tem menos coisa
`img = cv.medianBlur(img, 5)`
    dá uma embaçada
    reduz o ruído pra não ficar pontilhado esburacado feio
`_, new_img = cv.threshold(img, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU)`
    eu tentei fazer o /2
    histograma do slide... [docs](https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html)

