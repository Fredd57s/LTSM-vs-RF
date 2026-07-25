from flask import Flask, request, jsonify
import joblib
import pandas as pd
from sklearn.preprocessing import LabelEncoder 
import numpy as np

# IMPORTANTE: Nuevas importaciones para la red neuronal
from tensorflow.keras.models import load_model 

app = Flask(__name__)

print(" Cargando el modelo de Red Neuronal Recurrente (RNN)...")
# 1. Cargar el modelo .h5 de Keras y los archivos auxiliares
modelo = load_model('modelo_beth_rnn.h5')
scaler = joblib.load('scaler_rnn.joblib')
columnas = joblib.load('columnas_beth.joblib')
codificadores = joblib.load('codificadores_beth.joblib')
print(" ¡Modelo neuronal y escalador listos y esperando procesos!")

@app.route('/analizar', methods=['POST'])
def analizar_trafico():
    try:
        datos_json = request.get_json() # 1. Recibir el proceso sospechoso en JSON
        df_log = pd.DataFrame([datos_json]) 
        
        # 2. Rellenar columnas faltantes
        for col in columnas:
            if col not in df_log.columns:
                df_log[col] = 0 
        df_log = df_log[columnas]

        # 3. Traductor de texto a números
        for columna, codificador in codificadores.items():
            if columna in df_log.columns:
                valores = df_log[columna].astype(str).tolist()
                valores_codificados = []
                
                for val in valores:
                    try:
                        valores_codificados.append(codificador.transform([val])[0])
                    except ValueError:
                        valores_codificados.append(-1) # El escudo para palabras nuevas
                df_log[columna] = valores_codificados
                
        # 4. Llenar vacíos
        df_log = df_log.fillna(0) 

        # 5. ESCALAMIENTO (Obligatorio para la Red Neuronal)
        df_log_escalado = scaler.transform(df_log)

        # 6. REDIMENSIONAMIENTO A 3D (muestras, timesteps, features)
        df_log_rnn = df_log_escalado.reshape((df_log_escalado.shape[0], 1, df_log_escalado.shape[1]))

        # 7. Predicción Neuronal
        # La RNN con sigmoide devuelve una probabilidad (ej. 0.98), la convertimos a 1 o 0
        prediccion_prob = modelo.predict(df_log_rnn) 
        clase_resultado = int(prediccion_prob[0][0] > 0.5)  
        es_troyano = bool(clase_resultado == 1)  

        # 8. MOTOR HÍBRIDO MICHI (IA + Reglas Heurísticas Zero-Day)
        argumentos_crudos = str(datos_json.get("args", "")).lower()
        if not es_troyano:
            if "nc -l" in argumentos_crudos or "mkfifo" in argumentos_crudos or "/bin/bash" in argumentos_crudos:
                es_troyano = True
                clase_resultado = 1

        # 9. Preparar la respuesta JSON
        respuesta = {
            "clase_detectada": clase_resultado,
            "es_troyano": es_troyano,
            "alerta": "CRÍTICO: POSIBLE TROYANO EN ESCUCHA" if es_troyano else "Proceso Inofensivo"
        }
        return jsonify(respuesta), 200

    except Exception as e:
        print(f"❌ Error interno: {str(e)}")
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    # Levantamos el servidor
    app.run(host='0.0.0.0', port=5000, debug=True)