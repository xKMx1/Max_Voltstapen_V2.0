import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import seaborn as sns

# Wczytaj dane
df = pd.read_csv('./data/temp/esp32_logs.csv')

# Podstawowe informacje o danych
print("Podstawowe informacje:")
print(df.head())
print("\nStatystyki:")
print(df.describe())
print("\nBrakujące wartości:")
print(df.isnull().sum())

# Wizualizacja danych
fig, axes = plt.subplots(2, 3, figsize=(15, 10))

# Line error vs duty cycles
axes[0,0].scatter(df['line_error'], df['duty_left'], alpha=0.5)
axes[0,0].set_xlabel('Line Error')
axes[0,0].set_ylabel('Duty Left')
axes[0,0].set_title('Line Error vs Duty Left')

axes[0,1].scatter(df['line_error'], df['duty_right'], alpha=0.5)
axes[0,1].set_xlabel('Line Error')
axes[0,1].set_ylabel('Duty Right')
axes[0,1].set_title('Line Error vs Duty Right')

# Enkodery
axes[0,2].plot(df['enc_l'], label='Encoder Left')
axes[0,2].plot(df['enc_r'], label='Encoder Right')
axes[0,2].set_xlabel('Sample')
axes[0,2].set_ylabel('Encoder Value')
axes[0,2].set_title('Encoder Values')
axes[0,2].legend()

# Histogramy
axes[1,0].hist(df['line_error'], bins=50, alpha=0.7)
axes[1,0].set_xlabel('Line Error')
axes[1,0].set_title('Distribution of Line Error')

axes[1,1].hist(df['duty_left'], bins=50, alpha=0.7)
axes[1,1].set_xlabel('Duty Left')
axes[1,1].set_title('Distribution of Duty Left')

axes[1,2].hist(df['duty_right'], bins=50, alpha=0.7)
axes[1,2].set_xlabel('Duty Right')
axes[1,2].set_title('Distribution of Duty Right')

plt.tight_layout()
plt.show()

# Korelacje
correlation_matrix = df[['line_error', 'duty_left', 'duty_right', 'enc_l', 'enc_r']].corr()
plt.figure(figsize=(8, 6))
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
plt.title('Correlation Matrix')
plt.show()

# Przygotowanie danych do treningu
# Dodanie cech pochodnych
df['speed_diff'] = df['enc_l'] - df['enc_r']
df['avg_speed'] = (df['enc_l'] + df['enc_r']) / 2
df['duty_diff'] = df['duty_left'] - df['duty_right']

# Cecha z poprzednich wartości (jeśli potrzebne)
df['line_error_prev'] = df['line_error'].shift(1)
df['speed_diff_prev'] = df['speed_diff'].shift(1)

# Usuń NaN powstałe przez shift
df = df.dropna()

print(f"\nFinalne dane do treningu: {df.shape}")
print("Cechy dostępne:", df.columns.tolist())