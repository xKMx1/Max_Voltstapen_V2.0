import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import pickle

# Wczytaj dane (używając tego samego kodu analizy co wcześniej)
df = pd.read_csv('./data/temp/esp32_logs.csv')

# Dodanie cech pochodnych
df['speed_diff'] = df['enc_l'] - df['enc_r']
df['avg_speed'] = (df['enc_l'] + df['enc_r']) / 2
df['duty_diff'] = df['duty_left'] - df['duty_right']
df['line_error_prev'] = df['line_error'].shift(1)
df['speed_diff_prev'] = df['speed_diff'].shift(1)
df = df.dropna()

# Przygotowanie danych
X = df[['line_error', 'enc_l', 'enc_r', 'speed_diff', 'avg_speed', 
        'line_error_prev', 'speed_diff_prev']].values
y = df[['duty_left', 'duty_right']].values

# Normalizacja
scaler_X = StandardScaler()
scaler_y = StandardScaler()
X_scaled = scaler_X.fit_transform(X)
y_scaled = scaler_y.fit_transform(y)

# Podział danych
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y_scaled, test_size=0.2, random_state=42
)

# Konwersja do PyTorch tensors
X_train_tensor = torch.FloatTensor(X_train)
y_train_tensor = torch.FloatTensor(y_train)
X_test_tensor = torch.FloatTensor(X_test)
y_test_tensor = torch.FloatTensor(y_test)

# DataLoader
train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)

# Model Neural Network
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

# Inicjalizacja modelu
model = LineFollowerNet()
criterion = nn.MSELoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

print("Architektura modelu:")
print(model)
print(f"Liczba parametrów: {sum(p.numel() for p in model.parameters())}")

# Trening
num_epochs = 100
train_losses = []
val_losses = []

for epoch in range(num_epochs):
    model.train()
    epoch_loss = 0
    
    for batch_X, batch_y in train_loader:
        optimizer.zero_grad()
        outputs = model(batch_X)
        loss = criterion(outputs, batch_y)
        loss.backward()
        optimizer.step()
        epoch_loss += loss.item()
    
    # Walidacja
    model.eval()
    with torch.no_grad():
        val_outputs = model(X_test_tensor)
        val_loss = criterion(val_outputs, y_test_tensor)
    
    train_losses.append(epoch_loss / len(train_loader))
    val_losses.append(val_loss.item())
    
    if epoch % 10 == 0:
        print(f'Epoch [{epoch+1}/{num_epochs}], Train Loss: {train_losses[-1]:.4f}, Val Loss: {val_losses[-1]:.4f}')

# Ewaluacja
model.eval()
with torch.no_grad():
    test_outputs = model(X_test_tensor)
    test_loss = criterion(test_outputs, y_test_tensor)
    
    # Denormalizacja dla wizualizacji
    test_pred_unscaled = scaler_y.inverse_transform(test_outputs.numpy())
    test_actual_unscaled = scaler_y.inverse_transform(y_test_tensor.numpy())

print(f"\nWynik końcowy - Test Loss: {test_loss:.4f}")

# Wizualizacja wyników
plt.figure(figsize=(15, 5))

# Loss podczas treningu
plt.subplot(1, 3, 1)
plt.plot(train_losses, label='Train Loss')
plt.plot(val_losses, label='Validation Loss')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.title('Training History')
plt.legend()

# Predykcje duty_left
plt.subplot(1, 3, 2)
plt.scatter(test_actual_unscaled[:, 0], test_pred_unscaled[:, 0], alpha=0.5)
plt.plot([test_actual_unscaled[:, 0].min(), test_actual_unscaled[:, 0].max()], 
         [test_actual_unscaled[:, 0].min(), test_actual_unscaled[:, 0].max()], 'r--')
plt.xlabel('Actual Duty Left')
plt.ylabel('Predicted Duty Left')
plt.title('Duty Left: Actual vs Predicted')

# Predykcje duty_right
plt.subplot(1, 3, 3)
plt.scatter(test_actual_unscaled[:, 1], test_pred_unscaled[:, 1], alpha=0.5)
plt.plot([test_actual_unscaled[:, 1].min(), test_actual_unscaled[:, 1].max()], 
         [test_actual_unscaled[:, 1].min(), test_actual_unscaled[:, 1].max()], 'r--')
plt.xlabel('Actual Duty Right')
plt.ylabel('Predicted Duty Right')
plt.title('Duty Right: Actual vs Predicted')

plt.tight_layout()
plt.show()

# Zapisanie modelu
torch.save(model.state_dict(), 'line_follower_pytorch.pth')
torch.save(model, 'line_follower_complete.pth')

# Zapisanie scalerów
with open('scalers.pkl', 'wb') as f:
    pickle.dump({'scaler_X': scaler_X, 'scaler_y': scaler_y}, f)

print("\nModel PyTorch zapisany!")
print("Pliki:")
print("- line_follower_pytorch.pth (weights)")
print("- line_follower_complete.pth (cały model)")
print("- scalers.pkl")

# Eksport do ONNX (dla ESP32)
dummy_input = torch.randn(1, 7)
torch.onnx.export(model, dummy_input, "line_follower_model.onnx", 
                  export_params=True, opset_version=11, 
                  input_names=['input'], output_names=['output'])

print("- line_follower_model.onnx (gotowy dla ESP32)")