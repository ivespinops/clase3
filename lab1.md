# Bloque 2B — LAB 1: Tu primer scheduler (00:35–00:55)

## Antes de abrir el editor — 2 min de teoría puente

Vamos a hacer DOS versiones del mismo trabajo: (1) un script Python que se loguea cada 5 segundos usando la librería 'schedule' (sirve en Windows, Mac y Linux sin instalar nada) y (2) opcional para los que tienen Linux/WSL/Mac: meter ese mismo script en cron real. La meta del lab no es aprender cron a fondo; es sentir que 'una máquina hace algo solita' aunque tú cierres la laptop.

## Objetivo del lab

- Crear un script Python que escriba la hora actual a un archivo cada 5 segundos.
- Dejarlo corriendo 1 minuto. Abrir el archivo y ver 12 timestamps.
- Bonus: agendar el mismo script con cron (Linux/Mac) o Task Scheduler (Windows).

## Paso 1 — Instalar la librería (1 min)

```bash
# En tu terminal, dentro de tu venv (o sin venv, da igual para el lab):
pip install schedule
```

Si te pide `--break-system-packages`, agrégalo. Es una librería de 200 líneas, no rompe nada.

## Paso 2 — Crear lab1_scheduler.py (3 min)

```python
# lab1_scheduler.py
import schedule
import time
from datetime import datetime

ARCHIVO = 'pulso.log'

def latir():
    momento = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(ARCHIVO, 'a', encoding='utf-8') as f:
        f.write(f'{momento}  vivo\n')
    print(f'[{momento}] latido escrito en {ARCHIVO}')

# Cada 5 segundos llama a latir()
schedule.every(5).seconds.do(latir)

print('Scheduler arrancado. Ctrl-C para detener.')
while True:
    schedule.run_pending()
    time.sleep(1)
```

## Paso 3 — Correr y observar (3 min)

```bash
python lab1_scheduler.py
# Lo dejas 1 minuto. Vas a ver ~12 líneas en pulso.log.
# Ctrl-C para detenerlo.

# Verificar el resultado:
cat pulso.log     # Linux/Mac
type pulso.log    # Windows
```

Si ves 10–12 líneas con timestamps separados ~5 segundos, lo lograste. La máquina hizo algo SIN que tú apretaras nada cada 5 segundos.
