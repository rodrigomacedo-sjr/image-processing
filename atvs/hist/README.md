Equalização de Histograma (Global vs Local)

O segredo está em não aplicar a equalização direto no BGR.
A equalização direta nas 3 cores RGB ia distorcer tudo.

Sempre fazer: 
`hsv_img = cv.cvtColor(img, cv.COLOR_BGR2HSV)`
`h, s, v = cv.split(hsv_img)`

`global_eq`:
    Implementado na unha (slide 32).
    Acha o histograma `hist, _ = np.histogram(...)`
    Tira a probabilidade de cada pixel aparecer na imagem `pr = hist / (M * N)`
    Calcula a Função Cumulativa e multiplica pelo limite (L-1)=255: `np.round(255 * pr.cumsum())`
    No final, vetoriza substituindo os valores `v_eq = sk[v]`

`clahe_eq`:
    Aplica localmente. Quebra a imagem em grids de 8x8 (padrão)
    O `clipLimit=2.0` limita o contraste pra evitar que áreas de sombra ganhem muito ruído
