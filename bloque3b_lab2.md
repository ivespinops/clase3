# Bloque 3B — LAB 2: Tu primer logger profesional (01:30–01:50)

## Antes del editor — 2 min de teoría puente

Vamos a configurar UN logger con DOS handlers: uno que escribe a consola (lo que tú ves mientras desarrollas) y otro que escribe a archivo (lo que queda para auditar después). Al final vamos a llamarlo desde un 'mini-ETL' falso que tiene 3 pasos, uno de los cuales explota a propósito. La meta: ver cómo `log.info`, `log.warning`, `log.error` y `log.exception` se ven distinto en consola y en el archivo.

## Objetivo del lab

- Configurar logger con 2 handlers (consola + archivo).
- Generar 5 logs: 1 INFO, 1 WARNING, 1 ERROR, 1 EXCEPTION, 1 CRITICAL.
- Abrir el archivo y verificar el formato.

## Paso 1 — Crear lab2_logger.py (5 min)

```python
# lab2_logger.py
import logging
from logging.handlers import RotatingFileHandler

# 1) Logger nombrado (no usar root logger)
log = logging.getLogger('mi_etl')
log.setLevel(logging.DEBUG)   # captura todo, los handlers filtran

# 2) Formatter compartido
fmt = logging.Formatter(
    '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# 3) Handler 1: consola (INFO+)
console = logging.StreamHandler()
console.setLevel(logging.INFO)
console.setFormatter(fmt)

# 4) Handler 2: archivo rotativo (DEBUG+)
archivo = RotatingFileHandler('mi_etl.log', maxBytes=200_000, backupCount=3)
archivo.setLevel(logging.DEBUG)
archivo.setFormatter(fmt)

# 5) Conectar handlers al logger
log.addHandler(console)
log.addHandler(archivo)

# 6) Probar todos los niveles
log.debug('debug: detalles internos (sólo va al archivo)')
log.info('info: ETL arrancando')
log.warning('warning: hubo 2 filas con NaN')
log.error('error: la API externa devolvió 500')
log.critical('critical: la base de datos no responde')

# 7) Forzar una excepción real para log.exception
try:
    1 / 0
except ZeroDivisionError:
    log.exception('exception: división por cero — traceback completo abajo')
```

## Paso 2 — Correr y observar (3 min)

```bash
python lab2_logger.py

# En consola deberías ver INFO/WARNING/ERROR/CRITICAL/EXCEPTION
# (no aparece el DEBUG porque la consola está en nivel INFO)

# Mira el archivo: AHÍ sí está el DEBUG.
cat mi_etl.log    # Linux/Mac
type mi_etl.log   # Windows
```

## Paso 3 — Hacerlo rotar (2 min, opcional)

```python
# Agrega al final del script:
for i in range(20000):
    log.info(f'evento #{i} para forzar rotación')
```

```bash
# Vuelve a correr y revisa los archivos:
ls mi_etl.log*
# Deberías ver mi_etl.log, mi_etl.log.1, mi_etl.log.2, ...
```

## Qué te llevas del LAB 2

- Un logger puede mandar el MISMO mensaje a varios destinos con distintos filtros.
- DEBUG en archivo + INFO+ en consola = ruido controlado en pantalla, todo guardado para auditar.
- `log.exception()` es PARA esto: capturar errores con traceback completo.
- **Compartir en chat:** pega las 5 líneas que viste en consola.

## Trampa típica del LAB 2

Llamar a `logging.basicConfig()` **Y** agregar handlers manualmente: los mensajes se duplican porque hay handlers en el logger raíz **Y** en el tuyo. Si ves cada log doble, eso es. Usa un logger nombrado y **NO** llames `basicConfig`.
