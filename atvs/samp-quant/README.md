# Sampling and Quantization
## Proposed exercises
### Sampling
#### Exercise description
Write a program that simulates the process of
sampling an image, reducing the
spatial resolution of the resulting image.

• Choose an image with good resolution.
• Use only basic mathematical operations and
np.array manipulation
• Use OpenCV only to read the image.
• Reduce the spatial resolution of the resulting image.
• Use a parameter to control the spatial sampling interval
used.
• Do this for several different intervals.

#### Explanation
Na amostragem, escolhemos uma quantidade finita de pontos para representar a imagem analógica (a realidade) composta de infinitos pontos. A amostragem está ligada à quantidade de informação que se deseja guardar, quanto maior a amostragem, mais detalhes, mas em contrapartida, mais armazenamento é necessário.
A amostragem é comumente realizada de maneira uniforme, uma grade de pixels com o mesmo tamanho e espaçamento. Quanto mais pixels, maior é a resolução espacial e qualidade da imagem.
A amostragem converte a imagem analógica em uma matriz MxN de pontos (pixels). Nesse exercício, pegamos uma matriz NxM de entrada, escolhemos um nível de intensidade e agrupamos vários pixels da imagem de entrada, pegando a média de intensidade, e transformamos eum um único pixel na matriz de output, gerando uma imagem de saída com uma amostragem menor.
O arquivo `utils.py` armazena funcionalidades em comum como ler uma imagem ou gerar uma imagem de output. `main.py` exibe uma cli simples para facilitar a validação e teste do programa. `quantization.py` recebe a matriz de entrada, calcula como percorrer a imagem dependendo da intensidade selecionada e gera a imagem de output.

### Quantization
#### Exercise description
Write a program that simulates the process of
quantizing an image to levels
lower than the original image.
• Choose an image with sufficient color quantization,
 preferably with 256 intensities.
• Use only basic mathematical operations and
np.array manipulation
• Use OpenCV only to read the image
• Perform quantization, decreasing the intensity levels
at each step.
• Use a parameter to control the desired intensity
quantization level.
• Do this for several different intervals.

#### Explanation
TODO
