import tensorflow as tf
import numpy as np
import cv2
import sys
import os

# ------------------------
# Safety check for CLI args
# ------------------------
if len(sys.argv) < 2:
    print("Usage: python recycler_tflite_inference.py <path_to_image>")
    sys.exit(1)

img_path = sys.argv[1]

if not os.path.exists(img_path):
    print("Error: Image does not exist ->", img_path)
    sys.exit(1)

# ------------------------
# Load TFLite model
# ------------------------
interpreter = tf.lite.Interpreter(model_path="recyclable_classifier.tflite")
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# Expected input shape
input_shape = input_details[0]['shape'][1:3]  # (img_height, img_width)
img_height, img_width = input_shape

# ------------------------
# Load and preprocess image
# ------------------------
image = cv2.imread(img_path)

if image is None:
    print("Error: Unable to read the image file.")
    sys.exit(1)

image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
image_resized = cv2.resize(image, (img_width, img_height))
image_normalized = image_resized.astype("float32") / 255.0
input_data = np.expand_dims(image_normalized, axis=0)

# ------------------------
# Run inference
# ------------------------
interpreter.set_tensor(input_details[0]['index'], input_data)
interpreter.invoke()
output = interpreter.get_tensor(output_details[0]['index'])

probability = float(output[0][0])
predicted_class = "Recyclable" if probability > 0.5 else "Non-Recyclable"

# ------------------------
# Final Output
# ------------------------
print("\n===== TFLite Inference Result =====")
print(f"Image: {img_path}")
print(f"Prediction: {predicted_class}")
print(f"Confidence: {probability:.4f}")
print("====================================\n")
