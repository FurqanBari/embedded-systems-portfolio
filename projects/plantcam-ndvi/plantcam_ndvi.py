import cv2
import numpy as np
# Ensure fastiecm.py is in the same folder as this script
from fastiecm import fastiecm
from picamera2 import Picamera2

# 1. Initialize Picamera2
picam2 = Picamera2()
config = picam2.create_still_configuration(main={"size": (1920, 1088)})
picam2.configure(config)
picam2.start()

# 2. Capture the image directly into a NumPy array (BGR format for OpenCV)
# This replaces the old stream and picamera.array logic
original = picam2.capture_array()

# --- Functions (Remain the same) ---

def display(image, image_name):
    # Ensure image is float for processing
    disp_img = np.array(image, dtype=float)/255.0
    shape = disp_img.shape
    height = int(shape[0] / 3)
    width = int(shape[1] / 2)
    disp_img = cv2.resize(disp_img, (width, height))
    cv2.imshow(image_name, disp_img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

def contrast_stretch(im):
    in_min = np.percentile(im, 5)
    in_max = np.percentile(im, 95)
    out = (im - in_min) * (255.0 / (in_max - in_min))
    return np.clip(out, 0, 255) # Keep values within 0-255

def calc_ndvi(image):
    b, g, r = cv2.split(image)
    # NDVI formula: (NIR - Red) / (NIR + Red)
    # For Pi NoIR: NIR is often in the Blue channel
    bottom = (b.astype(float) + r.astype(float))
    bottom[bottom == 0] = 0.01 # Prevent divide by zero
    ndvi = (b.astype(float) - r) / bottom
    return ndvi

# --- Processing Pipeline ---

display(original, 'Original')

contrasted = contrast_stretch(original)
cv2.imwrite('contrasted.png', contrasted)

ndvi = calc_ndvi(contrasted)
# Stretch NDVI to 0-255 for visualization
ndvi_viz = ((ndvi + 1) * 127.5).astype(np.uint8) 
display(ndvi_viz, 'NDVI Viz')

color_mapped_image = cv2.applyColorMap(ndvi_viz, fastiecm)
display(color_mapped_image, 'Color mapped')
cv2.imwrite('color_mapped_image.png', color_mapped_image)

picam2.stop()
