from flask import Flask, request, jsonify
import joblib
import pandas as pd
from sklearn.preprocessing import LabelEncoder 

app = Flask(__name__)

print(" Cargando el modelo Random Forest Preventivo...")
modelo = joblib.load('modelo_beth_preventivo.joblib')
columnas = joblib.load('columnas_beth.joblib')
codificadores = joblib.load('codificadores_beth.joblib')
print(" ¡Modelo listo y esperando procesos sospechosos!")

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
                
        # 4. Llenar vacíos y predecir
        df_log = df_log.fillna(0) 
        prediccion = modelo.predict(df_log) 
        clase_resultado = int(prediccion[0])  
        es_troyano = bool(clase_resultado == 1)  

        # 🛡️ 5. MOTOR HÍBRIDO MICHI (IA + Reglas Heurísticas Zero-Day)
        # Si la IA no lo reconoció por ser un comando 100% nuevo, las firmas estáticas lo atrapan
        argumentos_crudos = str(datos_json.get("args", "")).lower()
        if not es_troyano:
            if "nc -l" in argumentos_crudos or "mkfifo" in argumentos_crudos or "/bin/bash" in argumentos_crudos:
                es_troyano = True
                clase_resultado = 1

        # 6. Preparar la respuesta JSON para enviar a tu Spring Boot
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