from flask import Flask, request, jsonify
import subprocess
import os
app = Flask(__name__)

@app.route('/bloquear', methods=['POST'])
def mitigar_amenaza():
    try:
        # 1. Recibir el PID desde Spring Boot
        datos = request.get_json()
        pid = datos.get("pid")

        if not pid:
            return jsonify({"error": "No se proporcionó un PID"}), 400

        print(f"\n [ALERTAAAAAAAAA] Orden de ejecución recibida para el PID: {pid}")
        try:
            ruta_ejecutable = os.readlink(f"/proc/{pid}/exe")
            if not ruta_ejecutable.startswith(("/bin/", "/usr/bin/", "/sbin/")):
                print(f" Revocando permisos de ejecución al archivo malicioso: {ruta_ejecutable}")
                subprocess.run(f"chmod -x {ruta_ejecutable}", shell=True)
            else:
                print(f" El ejecutable es del sistema ({ruta_ejecutable}). Solo se matará el proceso.")
        except Exception as e:
            print(f"No se pudo alterar permisos (quizás ya no existe): {e}")

        comando_kill = f"kill -9 {pid}"
        subprocess.run(comando_kill, shell=True)

        print(f"Proceso {pid} aniquilado con éxito.")
        return jsonify({"mensaje": f"Proceso {pid} mitigado y permisos revocados"}), 200

    except Exception as e:
        print(f"Error interno en el mitigador: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Agente Mitigador HIDS iniciado.")
    print("Esperando órdenes de aniquilación en el puerto 5001...")
    # Levantamos el servidor en el puerto  8099
    app.run(host='0.0.0.0', port=5001)
