# Setup minimo de logging: una sola llamada a basicConfig() y a usar.

import logging   # modulo estandar de Python para logging (no requiere instalar nada)

# basicConfig configura el LOGGER RAIZ una sola vez al arrancar el programa.
# Si lo llamas varias veces, solo la primera tiene efecto.
logging.basicConfig(
    level=logging.INFO,                                                 # nivel minimo: deja pasar INFO/WARNING/ERROR/CRITICAL, descarta DEBUG
    format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',    # formato de cada linea: hora | nivel | logger | mensaje
    datefmt='%Y-%m-%d %H:%M:%S'                                         # formato de la hora dentro de %(asctime)s
)

# getLogger() devuelve un "logger": el objeto desde el que emites mensajes (log.info, log.error, ...).
# Le pasamos __name__, que es una variable que Python pone sola con el nombre del archivo/modulo:
#   - Si corres este archivo directo, __name__ vale '__main__'.
#   - Si lo importas desde otro archivo, vale el nombre del modulo (ej: 'mi_app.etl').
# Asi cada modulo tiene su propio logger automaticamente, sin tener que escribir el nombre a mano.
log = logging.getLogger(__name__)

log.info('ETL iniciado')                                  # nivel INFO: evento normal del flujo
log.warning('Stock proyectado en negativo para SKU-42')   # nivel WARNING: algo raro pero no fatal
log.error('Fallo conexion a Postgres, reintentando...')   # nivel ERROR: algo fallo y se maneja

# Salida esperada en consola:
# 2026-05-15 10:23:01 | INFO     | __main__ | ETL iniciado
# 2026-05-15 10:23:02 | WARNING  | __main__ | Stock proyectado en negativo SKU-42
