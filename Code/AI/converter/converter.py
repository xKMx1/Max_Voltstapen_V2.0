import torch
import torch.nn as nn
import tensorflow as tf
import numpy as np

# DODAJ DEFINICJĘ KLASY LINEFOLLOVERNET (skopiowaną z treningu)
class LineFollowerNet(nn.Module):
    def __init__(self, input_size=7, hidden_size=32, output_size=2):
        super(LineFollowerNet, self).__init__()
        self.network = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_size, 16),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(16, 8),
            nn.ReLU(),
            nn.Linear(8, output_size)
        )
    
    def forward(self, x):
        return self.network(x)

# Teraz możesz załadować model
model = torch.load('line_follower_complete.pth', weights_only=False)
model.eval()

# Konwersja do TensorFlow Lite
dummy_input = torch.randn(1, 7)  # Przykładowe dane wejściowe

# Konwersja przez ONNX do TensorFlow
torch.onnx.export(
    model,
    dummy_input,
    "temp_model.onnx",
    export_params=True,
    opset_version=11,
    input_names=['input'],
    output_names=['output']
)

# Konwersja z ONNX do TensorFlow Lite
import onnx
import tf2onnx
from onnx_tf.backend import prepare

# Wczytaj model ONNX
onnx_model = onnx.load("temp_model.onnx")

# Konwertuj do TensorFlow
tf_rep = prepare(onnx_model)

# Zapisz jako SavedModel
tf_rep.export_graph("temp_saved_model")

# Konwertuj do TensorFlow Lite
converter = tf.lite.TFLiteConverter.from_saved_model("temp_saved_model")
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()

# Zapisz model TFLite
with open('line_follower_model.tflite', 'wb') as f:
    f.write(tflite_model)

print("Model przekonwertowany do TensorFlow Lite!")
print("Plik: line_follower_model.tflite")

# Sprawdź rozmiar modelu
import os
size = os.path.getsize('line_follower_model.tflite')
print(f"Rozmiar modelu: {size} bajtów ({size/1024:.2f} KB)")

# Test modelu TFLite
interpreter = tf.lite.Interpreter(model_content=tflite_model)
interpreter.allocate_tensors()

# Sprawdź szczegóły wejścia i wyjścia
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

print("\nSzczegóły modelu TFLite:")
print(f"Wejście: {input_details[0]['shape']}, typ: {input_details[0]['dtype']}")
print(f"Wyjście: {output_details[0]['shape']}, typ: {output_details[0]['dtype']}")

# Test predykcji
test_input = np.random.randn(1, 7).astype(np.float32)
interpreter.set_tensor(input_details[0]['index'], test_input)
interpreter.invoke()
output = interpreter.get_tensor(output_details[0]['index'])

print(f"\nTest predykcji:")
print(f"Wejście: {test_input}")
print(f"Wyjście: {output}")