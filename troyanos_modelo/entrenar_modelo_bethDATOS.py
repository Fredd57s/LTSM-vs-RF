import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import time # Importado para medir tiempos de ejecución
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from imblearn.under_sampling import RandomUnderSampler
from imblearn.over_sampling import SMOTE
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, roc_curve, auc
import joblib

# Configuración de estilo para gráficos científicos
sns.set_theme(style="whitegrid")

# Cronómetro global del script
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

print("3. Aplicando Train/Test Split (Particionamiento)...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)

conteo_sanos = sum(y_train == 0)
conteo_troyanos = sum(y_train == 1)

print("4. Balanceando con cálculos matemáticos dinámicos (SMOTE + UnderSampling)...")
tiempo_inicio_balanceo = time.time()
objetivo_sanos = int(conteo_sanos * 0.3)
objetivo_sanos = max(objetivo_sanos, conteo_troyanos + 1)

undersampler = RandomUnderSampler(sampling_strategy={0: objetivo_sanos}, random_state=42)
X_train_under, y_train_under = undersampler.fit_resample(X_train, y_train)

smote = SMOTE(sampling_strategy={1: objetivo_sanos}, random_state=42)
X_train_bal, y_train_bal = smote.fit_resample(X_train_under, y_train_under)
tiempo_fin_balanceo = time.time()

print("5. Entrenando el Random Forest 2.0...")
# --- INICIO DEL CRONÓMETRO DE ENTRENAMIENTO ---
tiempo_inicio_entrenamiento = time.time()
modelo = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
modelo.fit(X_train_bal, y_train_bal)
tiempo_fin_entrenamiento = time.time()
# --- FIN DEL CRONÓMETRO DE ENTRENAMIENTO ---

print("\n=======================================================")
print(" GENERANDO MÉTRICAS, THROUGHPUT Y GRÁFICOS ")
print("=======================================================\n")

# --- CÁLCULO DE INFERENCIA Y THROUGHPUT ---
tiempo_inicio_inferencia = time.time()
y_pred = modelo.predict(X_test)
tiempo_fin_inferencia = time.time()

tiempo_total_inferencia = tiempo_fin_inferencia - tiempo_inicio_inferencia
total_muestras_test = len(X_test)
throughput = total_muestras_test / tiempo_total_inferencia

y_prob = modelo.predict_proba(X_test)[:, 1]

# --- 1. MATRIZ DE CONFUSIÓN ---
cm = confusion_matrix(y_test, y_pred)
# Cálculo de FPR (Falsos Positivos / (Falsos Positivos + Verdaderos Negativos))
TN, FP, FN, TP = cm.ravel()
FPR = FP / (FP + TN)

plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False, annot_kws={"size": 14})
plt.title('Matriz de Confusión - Detección de Troyanos', fontsize=16)
plt.xlabel('Etiqueta Predicha', fontsize=14)
plt.ylabel('Etiqueta Real', fontsize=14)
plt.tight_layout()
plt.savefig('grafico_matriz_confusion.png', dpi=300)
print("  Gráfico 'grafico_matriz_confusion.png' guardado.")

# --- 2. CURVA ROC Y AUC ---
fpr, tpr, thresholds = roc_curve(y_test, y_prob)
roc_auc = auc(fpr, tpr)

plt.figure(figsize=(8, 6))
# Se ajustó a .5f para mostrar 5 decimales y evitar el 1.0000 puro
plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'Curva ROC (AUC = {roc_auc:.5f})') 
plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel('Tasa de Falsos Positivos (FPR)', fontsize=14)
plt.ylabel('Tasa de Verdaderos Positivos (TPR)', fontsize=14)
plt.title('Curva ROC (Receiver Operating Characteristic)', fontsize=16)
plt.legend(loc="lower right", fontsize=12)
plt.tight_layout()
plt.savefig('grafico_curva_roc.png', dpi=300)
print("  Gráfico 'grafico_curva_roc.png' guardado.")

# --- 3. FEATURE IMPORTANCE ---
importancias = modelo.feature_importances_
features = X.columns
importancia_df = pd.DataFrame({'Característica': features, 'Importancia_Num': importancias * 100})
importancia_df = importancia_df.sort_values(by='Importancia_Num', ascending=False)

plt.figure(figsize=(10, 6))
sns.barplot(x='Importancia_Num', y='Característica', data=importancia_df, palette='viridis')
plt.title('Importancia de Características (Feature Selection)', fontsize=16)
plt.xlabel('Nivel de Importancia (%)', fontsize=14)
plt.ylabel('Característica del Dataset', fontsize=14)
plt.tight_layout()
plt.savefig('grafico_feature_importance.png', dpi=300)
print("  Gráfico 'grafico_feature_importance.png' guardado.\n")

# --- IMPRESIÓN DE MÉTRICAS Y TIEMPOS EN CONSOLA ---
exactitud = accuracy_score(y_test, y_pred) * 100
print(f"🔹 Exactitud Global (Accuracy): {exactitud:.2f}%")
print(f"🔹 Tasa de Falsos Positivos (FPR): {FPR:.5f} ({FPR*100:.3f}%)")
print(f"🔹 Área Bajo la Curva (AUC): {roc_auc:.5f}\n")

print(" REPORTE DETALLADO (Precision, Recall, F1-Score a 4 decimales):")
# Se agregó digits=4 para mayor precisión científica
print(classification_report(y_test, y_pred, digits=4)) 

print("\n=======================================================")
print(" ANÁLISIS DE TIEMPOS Y RENDIMIENTO COMPUTACIONAL ")
print("=======================================================\n")
print(f" Tiempo de Balanceo de Datos (SMOTE+UnderSampling): {tiempo_fin_balanceo - tiempo_inicio_balanceo:.2f} segundos")
print(f" Tiempo de Entrenamiento (Fit del Modelo): {tiempo_fin_entrenamiento - tiempo_inicio_entrenamiento:.2f} segundos")
print(f" Tiempo de Inferencia (Predicción de {total_muestras_test} muestras): {tiempo_total_inferencia:.4f} segundos")
print(f" Throughput (Rendimiento del Modelo): {throughput:.2f} predicciones por segundo")

print("\n6. Exportando el modelo y configuraciones...")
joblib.dump(modelo, 'modelo_beth_preventivo.joblib')
joblib.dump(X.columns.tolist(), 'columnas_beth.joblib')
joblib.dump(codificadores, 'codificadores_beth.joblib')

tiempo_fin_total = time.time()
print(f" Tiempo Total de Ejecución del Script: {tiempo_fin_total - tiempo_inicio_total:.2f} segundos")
print(" ¡Todo ejecutado a la perfección!")