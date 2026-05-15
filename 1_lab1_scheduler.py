# LAB 1: Scheduler que escribe un "latido" a un archivo cada 5 segundos.

import schedule                  # libreria liviana para programar tareas en proceso
import time                      # para hacer sleep entre chequeos del scheduler
from datetime import datetime    # para obtener la hora actual de cada latido

ARCHIVO = 'pulso.log'             # nombre del archivo donde se acumulan los latidos

def latir():
    # Formatea la hora actual como string legible: "2026-05-15 10:23:45"
    momento = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    # Abre el archivo en modo 'a' (append) para NO sobrescribir lo anterior
    with open(ARCHIVO, 'a', encoding='utf-8') as f:
        f.write(f'{momento}  vivo\n')   # escribe una linea: timestamp + texto + salto
    print(f'[{momento}] latido escrito en {ARCHIVO}')   # feedback visual en consola

# Registra latir() para que se ejecute cada 5 segundos
schedule.every(5).seconds.do(latir)

print('Scheduler arrancado. Ctrl-C para detener.')
while True:                          # loop infinito: el scheduler vive aqui dentro
    schedule.run_pending()           # revisa si toca ejecutar alguna tarea registrada
    time.sleep(1)                    # espera 1 seg antes de revisar de nuevo (no quemar CPU)
