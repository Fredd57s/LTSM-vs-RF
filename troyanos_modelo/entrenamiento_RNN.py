import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import time
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from imblearn.under_sampling import RandomUnderSampler
from imblearn.over_sampling import SMOTE
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, roc_curve, auc

# Importes para la Red Neuronal Recurrente
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping

# Configuración de estilo
sns.set_theme(style="whitegrid")
tiempo_inicio_total = time.time()

print("1. Cargando el BETH Dataset...")
df_train = pd.read_csv('./dataset/labelled_training_data.csv')
df_test = pd.read_csv('./dataset/labelled_testing_data.csv')

df_completo = pd.concat([df_train, df_test], ignore_index=True)

print("2. Limpiando datos y traduciendo texto a números...")
columnas_a_borrar = ['timestamp', 'sus', 'processId', 'parentProcessId', 'userId', 'processName'] 
df_limpio = df_completo.drop(columns=columnas_a_borrar, errors='ignore')

codificadores = {}
for columna in df_limpio.select_dtypes(include=['object']).columns:
    le = LabelEncoder()
    df_limpio[columna] = le.fit_transform(df_limpio[columna].astype(str))
    codificadores[columna] = le

X = df_limpio.drop('evil', axis=1)
y = df_limpio['evil']

print("3. Aplicando Train/Test Split y Escalamiento...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)

# ESCALAMIENTO DE DATOS (Crucial para Redes Neuronales)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

conteo_sanos = sum(y_train == 0)
conteo_troyanos = sum(y_train == 1)

print("4. Balanceando con SMOTE + UnderSampling...")
tiempo_inicio_balanceo = time.time()
objetivo_sanos = int(conteo_sanos * 0.3)
objetivo_sanos = max(objetivo_sanos, conteo_troyanos + 1)

undersampler = RandomUnderSampler(sampling_strategy={0: objetivo_sanos}, random_state=42)
X_train_under, y_train_under = undersampler.fit_resample(X_train_scaled, y_train)

smote = SMOTE(sampling_strategy={1: objetivo_sanos}, random_state=42)
X_train_bal, y_train_bal = smote.fit_resample(X_train_under, y_train_under)
tiempo_fin_balanceo = time.time()

print("5. Redimensionando a 3D para la RNN...")
# Las RNN esperan (muestras, timesteps, features)
X_train_rnn = X_train_bal.reshape((X_train_bal.shape[0], 1, X_train_bal.shape[1]))
X_test_rnn = X_test_scaled.reshape((X_test_scaled.shape[0], 1, X_test_scaled.shape[1]))

print("6. Construyendo y Entrenando la Red Neuronal Recurrente (LSTM)...")
tiempo_inicio_entrenamiento = time.time()

# Arquitectura RNN
modelo = Sequential()
modelo.add(LSTM(64, input_shape=(X_train_rnn.shape[1], X_train_rnn.shape[2]), activation='tanh', return_sequences=True))
modelo.add(Dropout(0.2))
modelo.add(LSTM(32, activation='tanh'))
modelo.add(Dropout(0.2))
modelo.add(Dense(1, activation='sigmoid'))

modelo.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

# Early stopping para evitar sobreajuste
early_stop = EarlyStopping(monitor='val_loss', patience=3, restore_best_weights=True)

# Entrenamiento con validación interna
history = modelo.fit(X_train_rnn, y_train_bal, epochs=15, batch_size=128, 
                     validation_split=0.2, callbacks=[early_stop], verbose=1)

tiempo_fin_entrenamiento = time.time()

print("\n=======================================================")
print(" GENERANDO MÉTRICAS Y GRÁFICOS ")
print("=======================================================\n")

tiempo_inicio_inferencia = time.time()
y_prob = modelo.predict(X_test_rnn)
y_pred = (y_prob > 0.5).astype(int).flatten()
tiempo_fin_inferencia = time.time()

tiempo_total_inferencia = tiempo_fin_inferencia - tiempo_inicio_inferencia
total_muestras_test = len(X_test_rnn)
throughput = total_muestras_test / tiempo_total_inferencia

# --- 1. MATRIZ DE CONFUSIÓN ---
cm = confusion_matrix(y_test, y_pred)
TN, FP, FN, TP = cm.ravel()
FPR = FP / (FP + TN) if (FP + TN) > 0 else 0

plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False, annot_kws={"size": 14})
plt.title('Matriz de Confusión - Detección de Troyanos (RNN)', fontsize=16)
plt.xlabel('Etiqueta Predicha', fontsize=14)
plt.ylabel('Etiqueta Real', fontsize=14)
plt.tight_layout()
plt.savefig('grafico_matriz_confusion_rnn.png', dpi=300)

# --- 2. CURVA ROC Y AUC ---
fpr, tpr, thresholds = roc_curve(y_test, y_prob)
roc_auc = auc(fpr, tpr)

plt.figure(figsize=(8, 6))
plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'Curva ROC (AUC = {roc_auc:.5f})') 
plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel('Tasa de Falsos Positivos (FPR)', fontsize=14)
plt.ylabel('Tasa de Verdaderos Positivos (TPR)', fontsize=14)
plt.title('Curva ROC - RNN', fontsize=16)
plt.legend(loc="lower right", fontsize=12)
plt.tight_layout()
plt.savefig('grafico_curva_roc_rnn.png', dpi=300)

# --- 3. CURVAS DE ENTRENAMIENTO (Pérdida y Exactitud) ---
plt.figure(figsize=(12, 5))
plt.subplot(1, 2, 1)
plt.plot(history.history['loss'], label='Pérdida (Entrenamiento)')
plt.plot(history.history['val_loss'], label='Pérdida (Validación)')
plt.title('Evolución de la Pérdida (Loss)')
plt.legend()

plt.subplot(1, 2, 2)
plt.plot(history.history['accuracy'], label='Exactitud (Entrenamiento)')
plt.plot(history.history['val_accuracy'], label='Exactitud (Validación)')
plt.title('Evolución de la Exactitud (Accuracy)')
plt.legend()
plt.tight_layout()
plt.savefig('grafico_entrenamiento_rnn.png', dpi=300)

# Ojo: Las redes neuronales no tienen "feature_importances_" nativo como Random Forest, 
# por lo que ese gráfico se omite en este script.

print(f" Exactitud Global (Accuracy): {accuracy_score(y_test, y_pred) * 100:.2f}%")
print(f" Tasa de Falsos Positivos (FPR): {FPR:.5f} ({FPR*100:.3f}%)")
print(f" Área Bajo la Curva (AUC): {roc_auc:.5f}\n")
print(" REPORTE DETALLADO:")
print(classification_report(y_test, y_pred, digits=4)) 

print(f" Tiempo de Entrenamiento (Fit del Modelo): {tiempo_fin_entrenamiento - tiempo_inicio_entrenamiento:.2f} segundos")
print(f" Throughput: {throughput:.2f} predicciones por segundo")

# Exportar modelo en formato h5 (estándar para Keras)
modelo.save('modelo_beth_rnn.h5')
joblib.dump(scaler, 'scaler_rnn.joblib')
joblib.dump(X.columns.tolist(), 'columnas_beth.joblib')
joblib.dump(codificadores, 'codificadores_beth.joblib')

print(f" Tiempo Total de Ejecución: {time.time() - tiempo_inicio_total:.2f} segundos")