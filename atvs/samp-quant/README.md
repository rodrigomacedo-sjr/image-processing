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
TODO
