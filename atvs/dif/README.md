Detector de Desmatamento

Lógica no `detector.py`:
A) Resize forçado na img2 para bater com o tamanho da img1 e conversão `COLOR_BGR2GRAY`
B) Diferença aritmética com `cv.absdiff`. Onde não mudou nada fica preto (0)
C/D) A máscara binária sai com o `cv.threshold` cortando tudo que é abaixo de 30 e jogando pra 255 o resto. `cv.morphologyEx` pra limpar
E) Pintar de vermelho: cria uma camada vermelha `red_layer`, corta usando a máscara (AND) e soma em cima da imagem original `addWeighted`
