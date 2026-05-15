# Logging estructurado en JSON: ideal para CloudWatch, Datadog, ELK, etc.

# pip install python-json-logger   <- libreria externa que provee un Formatter JSON
import logging
from pythonjsonlogger import jsonlogger   # importa el formatter JSON

log = logging.getLogger()        # logger raiz (sin nombre) — uso simple, una sola app
log.setLevel(logging.INFO)       # acepta INFO y superiores

h = logging.StreamHandler()      # escribe a consola (stderr)
# JsonFormatter convierte cada record en un JSON. Los campos que listas aqui
# son los que SIEMPRE apareceran; los extra= se agregan dinamicamente.
h.setFormatter(jsonlogger.JsonFormatter(
    '%(asctime)s %(levelname)s %(name)s %(message)s'
))
log.addHandler(h)

# El parametro extra={} agrega campos arbitrarios al JSON sin tocar el mensaje.
# Estos campos se vuelven FILTRABLES en cualquier sistema de logs moderno.
log.info('extraccion_completa', extra={
    'filas': 12340,
    'duracion_seg': 23.4,
    'fuente': 'api-shopify'
})

# Salida (una linea por log, JSON valido):
# {"asctime":"2026-05-15 10:23:01","levelname":"INFO",
#  "name":"root","message":"extraccion_completa",
#  "filas":12340,"duracion_seg":23.4,"fuente":"api-shopify"}
