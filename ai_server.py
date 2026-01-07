import tensorflow as tf
import paho.mqtt.client as mqtt

# ---------------- MQTT ----------------
BROKER = "broker.emqx.io"
PORT = 1883
USERNAME = "emqx"
PASSWORD = "public"

# Topics
TOPIC_IR = "stem_project/sensor/cars_count"
TOPIC_ULTRA = "stem_project/sensor/ultrasonic"
TOPIC_TRAFFIC = "stem_project/traffic_light"

# ---------------- Model ----------------
MODEL_PATH = r"C:\Users\radwa\Desktop\TESLA\traffic_model.h5"
model = tf.keras.models.load_model(MODEL_PATH)
print("✅ AI model loaded successfully")
print("Model expects input shape:", model.input_shape)

# Store latest sensor values
latest_cars = None
latest_distance = None

# ---------------- MQTT callbacks ----------------
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Connected to MQTT broker")
        client.subscribe(TOPIC_IR)
        client.subscribe(TOPIC_ULTRA)
    else:
        print(f"⚠️ MQTT connection failed, return code {rc}")

def on_message(client, userdata, msg):
    global latest_cars, latest_distance

    message = msg.payload.decode()
    print(f"[MQTT] {msg.topic}: {message}")

    # Update latest sensor values
    try:
        if msg.topic == TOPIC_IR:
            latest_cars = int(message)
        elif msg.topic == TOPIC_ULTRA:
            latest_distance = float(message)
    except Exception as e:
        print("⚠️ Sensor data error:", e)
        return

    # Predict only if both values are available
    if latest_cars is not None and latest_distance is not None:
        try:
            # Prepare input as float array with shape (1,2)
            input_data = [[float(latest_cars), float(latest_distance)]]
            pred = model.predict(input_data, verbose=0)
            state = pred.argmax()  # 0=Red, 1=Yellow, 2=Green

            if state == 0: client.publish(TOPIC_TRAFFIC, "R")
            elif state == 1: client.publish(TOPIC_TRAFFIC, "Y")
            else: client.publish(TOPIC_TRAFFIC, "G")

            print(f"⏳ Prediction: {pred} | Traffic Light: {['R','Y','G'][state]}")
        except Exception as e:
            print("⚠️ AI prediction error:", e)

# ---------------- MQTT client ----------------
client = mqtt.Client("AI_Server")
client.username_pw_set(USERNAME, PASSWORD)
client.on_connect = on_connect
client.on_message = on_message

# ---------------- Connect and loop ----------------
while True:
    try:
        if not client.is_connected():
            client.connect(BROKER, PORT, 60)
        client.loop_forever()
    except Exception as e:
        print("⚠️ MQTT connection error:", e)