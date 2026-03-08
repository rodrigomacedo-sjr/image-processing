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
In sampling, we choose a finite number of points to represent the analog image (reality) composed of infinite points. Sampling is linked to the amount of information you want to store; the higher the sampling, the more detail, but on the other hand, the more storage is required.
Sampling is commonly performed uniformly, using a grid of pixels with the same size and spacing. The more pixels, the higher the spatial resolution and image quality.
Sampling converts the analog image into an MxN matrix of points (pixels). In this exercise, we take an NxM input matrix, choose an intensity level, and group several pixels from the input image, taking the average intensity, and transform it into a single pixel in the output matrix, generating an output image with a lower sampling rate.
The `utils.py` file stores common functionalities such as reading an image or generating an output image. `main.py` displays a simple CLI to facilitate program validation and testing. `quantization.py` receives the input matrix, calculates how to traverse the image depending on the selected intensity, and generates the output image.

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
Na quantização, a amplitude de cores/valores/intensidades é transformada do infinito do mundo analógico para um número discreto de possibilidades. É a escolha da cor dentro de uma imagem, leva em conta as subcores de uma certa área e escolhe uma para definir o pixel que representa aquela área.
Normalmente o processo é realizado tomando o valor máximo e mínimo e dividindo o intervalo em partes iguais de acordo com a quantidade possível. Quando a intensidade é representada em bits, temos ***2^n*** possibilidades para ***n*** bits. Se uma imagem é quantizada em 256 tons, são necessários 8 bits (1 byte) para cada pixel na memória.
Juntando os dois conceitos, uma imagem pode ser representada como uma matriz de intensidades da quantização. A partir disso podemos resolver o exercício calculando para cada valor dessa matriz um novo valor pertencente a um conjunto cada vez menor de possibilidades.
Assim como no exercício anterior, `utils.py` e `main.py` são compartilhadas, `main.py` permitindo escolher diferentes níveis de quantização que representam a diminuição da intensidade da imagem de output. `sampling.py` recebe os parâmetros e gera a imagem de output.
