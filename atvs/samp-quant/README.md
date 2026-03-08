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
Sampling converts the analog image into an MxN matrix of points (pixels). In this exercise, we take an NxM input matrix, choose an intensity level, and group several pixels from the input image into "sub blocks" based on `block_size`, taking the average intensity, and transform it into a single pixel in the output matrix, generating an smaller output image with a lower sampling rate.
The `sampling.py` file contains the logic to iterate through these blocks and perform the averaging. `main.py` organizes things and displays the input and output images.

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
In quantization, the amplitude of colors/values/intensities is transformed from the continuous analog world into a discrete number of possibilities. It involves choosing a specific value to represent a range of intensities in a certain area.

Normally, the process is performed by taking the maximum and minimum values and dividing the interval into equal parts (bins) according to the desired quantity. In this implementation, we use vectorized NumPy operations to map the original 256 intensities into fewer "buckets." By using integer division (//) by the bin_size and then multiplying back, we force pixels into the nearest discrete intensity level.

The quantization.py file implements this logic efficiently without explicit loops, applying the math across the entire np.array at once. main.py allows for the testing of different quantization levels (such as 2, 4, or 16 levels) to observe the effect change the image from smooth to blocky colors.
