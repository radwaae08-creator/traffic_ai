from tensorflow.keras.models import load_model
import numpy as np

# Load the trained model
model = load_model("traffic_model.h5")

# Get inputs from user
ir_count = float(input("Enter IR_count: "))
distance_cm = float(input("Enter distance_cm: "))

# Create input array
test_input = np.array([[ir_count, distance_cm]])

# Make prediction
prediction = model.predict(test_input)

# Get predicted class number
predicted_class = int(np.argmax(prediction))

# Convert class number to command
command = f"COMMAND_{predicted_class}"

# Print command
print("Command:", command)

