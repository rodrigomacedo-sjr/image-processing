import cv2 as cv
import sampling
import quantization

img = cv.imread("input.jpg", cv.IMREAD_GRAYSCALE)

# Bigger block size, lower quality
sampled = sampling.reduce_spatial_resolution(img, 8) 

# More color levels, more detail
quantized = quantization.reduce_intensity_levels(img, 4)

cv.imshow("Original", img)
cv.imshow("Sampled", sampled)
cv.imshow("Quantized", quantized)

cv.waitKey(0)
cv.destroyAllWindows()
