import torch
import torch.nn as nn
import numpy as np

# Definicja klasy LineFollowerNet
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

# Załaduj model
model = torch.load('line_follower_complete.pth', weights_only=False)
model.eval()

# Konwersja do ONNX
dummy_input = torch.randn(1, 7)
torch.onnx.export(
    model,
    dummy_input,
    "line_follower_model.onnx",
    export_params=True,
    opset_version=11,
    input_names=['input'],
    output_names=['output'],
    dynamic_axes={'input': {0: 'batch_size'}, 'output': {0: 'batch_size'}}
)

print("Model PyTorch przekonwertowany do ONNX!")
print("Plik: line_follower_model.onnx")

# Sprawdź rozmiar
import os
size = os.path.getsize('line_follower_model.onnx')
print(f"Rozmiar modelu: {size} bajtów ({size/1024:.2f} KB)")

# Test modelu ONNX (jeśli masz onnxruntime)
try:
    import onnxruntime as ort
    
    # Stwórz sesję inference
    session = ort.InferenceSession("line_follower_model.onnx")
    
    # Sprawdź wejścia i wyjścia
    input_name = session.get_inputs()[0].name
    output_name = session.get_outputs()[0].name
    
    print(f"\nSzczegóły modelu ONNX:")
    print(f"Wejście: {input_name}, shape: {session.get_inputs()[0].shape}")
    print(f"Wyjście: {output_name}, shape: {session.get_outputs()[0].shape}")
    
    # Test predykcji
    test_input = np.random.randn(1, 7).astype(np.float32)
    result = session.run([output_name], {input_name: test_input})
    
    print(f"\nTest predykcji:")
    print(f"Wejście: {test_input}")
    print(f"Wyjście: {result[0]}")
    
except ImportError:
    print("\nAby przetestować model ONNX, zainstaluj: pip install onnxruntime")
    print("Model ONNX jest gotowy do użycia!")