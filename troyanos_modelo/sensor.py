import time
import subprocess
import requests
import socket
import os

API_URL = "http://192.168.1.2:8080/api/logs/analizar"

procesos_conocidos = set()
print("Sensor HIDS Activo en Ubuntu.")
print("Buscando procesos en estado LISTENING (Modo Preventivo)...")

while True:
    try:
        comando = "ss -nltp | grep LISTEN"
        resultado = subprocess.run(comando, shell=True, capture_output=True, text=True)
        lineas = resultado.stdout.strip().split('\n')
        for linea in lineas:
            if not linea or "users:((" not in linea:
                continue   
            # Extraer la información cruda del comando ss
            extraer_info = linea.split("users:((")[1].split("))")[0]
            partes = extraer_info.split(",")
            nombre_proceso = partes[0].replace('"', '')
            pid = partes[1].split("=")[1]            
            # Si es un proceso ya escaneado, se lo ignora
            if pid in procesos_conocidos:
                continue
            try:
                with open(f"/proc/{pid}/cmdline", "r") as f:
                    args_raw = f.read().replace('\x00', ' ').strip()
                    args = args_raw if args_raw else nombre_proceso
                    args_num = len(args.split())
            except Exception:
                args = nombre_proceso
                args_num = 1
                
            host_name = socket.gethostname()
            datos_ia = {
                "returnValue": 0, 
                "threadId": int(pid),
                "args": args, 
                "hostName": host_name,
                "eventName": "NetworkListen",
                "eventId": 1010,
                "argsNum": args_num,
                "stackAddresses": "0x0",
                "mountNamespace": "mnt"
            }
            
            print(f"\nNUEVO PROCESO DETECTADO: {nombre_proceso} (PID: {pid})")
            print(f"Enviando telemetría conductual a la IA...")
            try:
                requests.post(API_URL, json=datos_ia, timeout=3)
            except Exception as e:
                print(f"Error al conectar con la IA: {e}")
                
            # Se guarda en memoria para no volver a reportarlo
            procesos_conocidos.add(pid)
    except Exception as e:
        print(f"Error en el sensor: {e}")
    # Escanea el sistema operativo cada 3 segundos
    time.sleep(3)