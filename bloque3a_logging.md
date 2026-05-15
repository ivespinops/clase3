# Bloque 3A — Logging en Python: teoría (01:05–01:30)

## La analogía del médico (2 min de intro)

Un sistema sin logs es como un paciente que se cae al suelo: ves que está mal, pero no sabes por qué. Un sistema con buenos logs es como un paciente con expediente clínico: ves desde cuándo siente el síntoma, qué medicamento tomó, qué pasó antes del desmayo. Logging es eso: el expediente clínico de tu software.

## Por qué print() no basta (5 min)

Cuando estás aprendiendo, `print()` funciona. Cuando pasas a producción, `print()` te traiciona:

- Imprime a stdout sin contexto (sin timestamp, sin nivel, sin de qué módulo viene).
- No puedes apagar mensajes verbosos sin borrar líneas de código.
- No puedes filtrar por severidad.
- No persiste a archivo de forma robusta.
- Mezclar logs de varios procesos da una pasta ilegible.
- No tiene formato estructurado: parsear con regex es frágil.

### Frase para repetir

> "Logging es el regalo que tu yo de las 3 AM le hace a tu yo de las 3 PM."

## Niveles canónicos (5 min)

| Nivel | Cuándo usarlo |
|---|---|
| **DEBUG** | Detalle fino para diagnosticar (variables intermedias, queries SQL ejecutadas). |
| **INFO** | Eventos normales del flujo ("comenzó ETL", "procesadas 1234 filas"). |
| **WARNING** | Algo inesperado pero no fatal ("100 filas con NULL en columna X"). |
| **ERROR** | Algo falló y debió manejarse ("no se pudo conectar a BD, reintentando"). |
| **CRITICAL** | Falla grave que detiene el proceso ("corrupted state, exiting"). |

### Heurística

Si el evento requiere acción humana en menos de 1 hora, es **ERROR** o **CRITICAL**. Si requiere acción humana en horas/días, es **WARNING**. Si nadie va a actuar, es **INFO**. Si solo te sirve mientras debugueas, es **DEBUG**.

## Setup mínimo, pero útil (5 min)

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

log = logging.getLogger(__name__)

log.info('ETL iniciado')
log.warning('Stock proyectado en negativo para SKU-42')
log.error('Falló conexión a Postgres, reintentando...')

# Salida:
# 2026-05-15 10:23:01 | INFO     | __main__ | ETL iniciado
# 2026-05-15 10:23:02 | WARNING  | __main__ | Stock proyectado en negativo SKU-42
```

## Loggers nombrados (la práctica recomendada, 5 min)

```python
# En cada módulo:
import logging
log = logging.getLogger(__name__)  # toma el nombre del módulo automáticamente

# extraer.py     -> logger 'extraer'
# transformar.py -> logger 'transformar'
# main.py        -> logger '__main__'

# Esto te permite filtrar por módulo en el log final:
# 2026-05-15 10:23:01 | INFO  | extraer    | descargando archivo...
# 2026-05-15 10:23:05 | INFO  | transformar | procesando 1234 filas

# Y configurar niveles distintos por módulo:
logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
logging.getLogger('boto3').setLevel(logging.WARNING)
logging.getLogger('mi_app').setLevel(logging.DEBUG)
```

## Handlers: a dónde van los logs (10 min)

```python
import logging
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler

log = logging.getLogger('etl')
log.setLevel(logging.DEBUG)

fmt = logging.Formatter(
    '%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s'
)

# 1) Consola (solo INFO en adelante)
consola = logging.StreamHandler()
consola.setLevel(logging.INFO)
consola.setFormatter(fmt)

# 2) Archivo rotado por tamaño (10 MB, máx 5 archivos)
archivo = RotatingFileHandler('etl.log', maxBytes=10_000_000, backupCount=5)
archivo.setLevel(logging.DEBUG)
archivo.setFormatter(fmt)

# 3) Archivo rotado por tiempo (uno por día, mantener 30)
diario = TimedRotatingFileHandler('etl_daily.log', when='midnight', backupCount=30)
diario.setLevel(logging.INFO)
diario.setFormatter(fmt)

log.addHandler(consola)
log.addHandler(archivo)
log.addHandler(diario)

log.info('Pipeline arrancó')
log.debug('Solo aparecerá en archivo, no en consola')
```

**Punto clave:** el logger tiene un nivel global, los handlers tienen su propio nivel. Un mensaje pasa si el logger lo permite **Y** el handler lo permite. Por eso `log.setLevel(DEBUG)` pero handler consola en `INFO` funciona: el debug llega al archivo pero no a consola.

## JSON logging para producción (8 min)

Los servicios cloud (CloudWatch, Datadog, ELK) consumen mejor logs en JSON: cada campo se vuelve filtrable y graficable. Esta es la forma 2026 de hacer logging.

```python
# pip install python-json-logger
import logging
from pythonjsonlogger import jsonlogger

log = logging.getLogger()
log.setLevel(logging.INFO)

h = logging.StreamHandler()
h.setFormatter(jsonlogger.JsonFormatter(
    '%(asctime)s %(levelname)s %(name)s %(message)s'
))
log.addHandler(h)

log.info('extraccion_completa', extra={
    'filas': 12340,
    'duracion_seg': 23.4,
    'fuente': 'api-shopify'
})

# Salida (una línea):
# {"asctime":"2026-05-15 10:23:01","levelname":"INFO",
#  "name":"root","message":"extraccion_completa",
#  "filas":12340,"duracion_seg":23.4,"fuente":"api-shopify"}
```

### La idea poderosa

Loguear estructurado en JSON. Mañana, cuando llegue ELK o CloudWatch Insights (Clase 5), esos campos se vuelven filtros y dashboards **sin reescribir nada**. Lo que parece extra trabajo hoy te ahorra DÍAS después.

## Buenas prácticas resumidas (4 min)

- Loguea entradas y salidas de cada función importante (cuántas filas entraron, cuántas salieron).
- Loguea decisiones de negocio ("se descartaron 12 filas por monto<=0").
- **Nunca** loguees datos sensibles (passwords, tokens, RUTs, tarjetas, emails).
- Usa nivel DEBUG para detalle, INFO para narrativa, WARNING/ERROR para problemas reales.
- Una línea por evento. Si necesitas estructura, usa JSON, no líneas multi-línea.
- Incluye contexto que permita debugging: `request_id`, `user_id`, `transaction_id`.
- Usa `log.exception()` dentro de `except`, no `log.error()`: te trae el stack gratis.

## Anti-patrones a evitar (3 min)

- `logging.info(f'Procesando: {df}')` → vas a inundar el log con un DataFrame de 1 GB.
- `try: ... except: log.error('falló')` → captura todo y oculta el stack. Usa `log.exception()`.
- Mezclar `print()` y `logging` → un solo flujo o el otro.
- Loguear secrets aunque sea por accidente. Filtra con un `Filter` custom o usa sanitización.
- Configurar logging dentro de cada módulo (deja `basicConfig` solo al entry point).

## Ejemplo de Filter para sanitizar (3 min)

```python
import re

class SanitizeFilter(logging.Filter):
    """Reemplaza patrones sensibles antes de loggear."""
    PATTERNS = [
        (re.compile(r'password=\S+', re.I), 'password=***'),
        (re.compile(r'\b[A-Z0-9]{20,}\b'), '***KEY***'),  # access keys
        (re.compile(r'\d{1,2}[.-]\d{3}[.-]\d{3}[-]?\w'), '***RUT***'),
    ]
    def filter(self, record):
        msg = record.getMessage()
        for pat, repl in self.PATTERNS:
            msg = pat.sub(repl, msg)
        record.msg = msg
        record.args = ()
        return True

log.addFilter(SanitizeFilter())
```

## Cierre del bloque teórico (2 min)

- `logging` > `print`, siempre.
- Niveles + handlers + formatters = sistema flexible.
- JSON estructurado en producción.
- Filtrar datos sensibles antes de que toquen el log.
