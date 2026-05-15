# LAB 2: Logger profesional con consola + archivo rotativo, demostrando los 6 niveles.

import logging
from logging.handlers import RotatingFileHandler   # handler con rotacion por tamano

# 1) Creamos un logger con nombre propio: 'mi_etl'.
#    Un logger es el "objeto" desde el que tu codigo emite mensajes (log.info, log.error, etc.).
#    Python ya trae un logger global llamado "root", pero lo comparten todas las librerias
#    que tambien hacen logging — los mensajes se mezclan y se hace dificil filtrar.
#    Por eso la buena practica es: cada aplicacion pide SU PROPIO logger con un nombre claro.
log = logging.getLogger('mi_etl')

# setLevel define el nivel MINIMO que el logger procesa.
# DEBUG es el mas bajo, asi que aqui dejamos pasar TODO (DEBUG, INFO, WARNING, ERROR, CRITICAL).
# Despues, cada handler (consola, archivo, ...) decide cuales acepta segun su propio nivel.
log.setLevel(logging.DEBUG)

# 2) Formatter compartido entre todos los handlers (formato uniforme en ambos destinos)
fmt = logging.Formatter(
    '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',   # hora | nivel | logger | mensaje
    datefmt='%Y-%m-%d %H:%M:%S'                                  # formato de la hora
)

# 3) Handler 1: CONSOLA — solo INFO o mayor (DEBUG se queda fuera de la pantalla)
console = logging.StreamHandler()
console.setLevel(logging.INFO)
console.setFormatter(fmt)

# 4) Handler 2: ARCHIVO rotativo — DEBUG o mayor (todo el detalle queda persistido)
#    Cuando mi_etl.log supera 200 KB pasa a mi_etl.log.1, .2, .3 (mantiene 3 backups).
archivo = RotatingFileHandler('mi_etl.log', maxBytes=200_000, backupCount=3)
archivo.setLevel(logging.DEBUG)
archivo.setFormatter(fmt)

# 5) Conectar AMBOS handlers al mismo logger
log.addHandler(console)
log.addHandler(archivo)

# 6) Probar todos los niveles: en consola veras 4, en el archivo veras los 5 (incluye DEBUG)
log.debug('debug: detalles internos (solo va al archivo)')   # filtrado por consola, guardado en archivo
log.info('info: ETL arrancando')                              # nivel narrativo normal
log.warning('warning: hubo 2 filas con NaN')                  # algo raro pero no fatal
log.error('error: la API externa devolvio 500')               # algo fallo y se maneja
log.critical('critical: la base de datos no responde')        # falla grave del proceso

# 7) log.exception() = log.error() PERO ademas agrega el traceback completo automaticamente.
#    SOLO se usa dentro de un except:.
try:
    1 / 0                                                       # provoca ZeroDivisionError
except ZeroDivisionError:
    log.exception('exception: division por cero - traceback completo abajo')
