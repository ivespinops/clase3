# Logger con 3 handlers en paralelo: consola + archivo rotado por tamano + archivo rotado por tiempo.

import logging
# Un "handler" es el DESTINO al que llegan los mensajes (consola, archivo, mail, etc.).
# Aqui importamos dos handlers especiales que escriben a ARCHIVO pero con rotacion automatica,
# para evitar que un solo archivo de log crezca para siempre hasta llenar el disco:
#
#   - RotatingFileHandler:      cuando el archivo llega a cierto TAMANO (ej. 10 MB),
#                               lo renombra (etl.log -> etl.log.1) y empieza uno nuevo.
#   - TimedRotatingFileHandler: cada cierto TIEMPO (cada medianoche, cada hora, etc.),
#                               cierra el archivo y empieza uno nuevo con fecha en el nombre.
#
# Asi nunca tienes un archivo gigante imposible de abrir: tienes varios archivos pequenos
# y los mas viejos se pueden borrar automaticamente.
# Estos handlers viven en el submodulo logging.handlers (no en logging directo)
# porque son "avanzados" — son los que se usan en sistemas reales en produccion.
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler

# Creamos un "logger" con nombre propio: 'etl'.
# Un logger es el "objeto" que tu codigo usa para emitir mensajes (log.info, log.error, etc.).
# Python tiene un logger por defecto sin nombre llamado "root" — funciona, pero es global y compartido
# con cualquier libreria que tambien loguee, asi que se mezclan los mensajes y es dificil filtrar.
# Por eso la buena practica es: cada aplicacion o modulo pide SU PROPIO logger con un nombre claro.
# Asi puedes, por ejemplo, subir el detalle solo del logger 'etl' sin afectar a los demas.
log = logging.getLogger('etl')

# setLevel define el nivel MINIMO que el logger aceptara procesar.
# DEBUG es el nivel mas bajo, asi que con esto el logger deja pasar TODOS los mensajes
# (DEBUG, INFO, WARNING, ERROR, CRITICAL). Despues, cada handler decide cuales se queda el.
log.setLevel(logging.DEBUG)

# Formatter compartido por los 3 handlers (incluye %(lineno)d = numero de linea del log call)
fmt = logging.Formatter(
    '%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s'
)

# 1) Handler de CONSOLA: solo muestra INFO o mayor (descarta DEBUG ruidoso en pantalla)
consola = logging.StreamHandler()        # StreamHandler escribe a stderr por defecto
consola.setLevel(logging.INFO)
consola.setFormatter(fmt)

# 2) Handler de ARCHIVO rotado por TAMANO: cuando etl.log llega a 10 MB,
#    pasa a etl.log.1, etl.log.2, ... y mantiene maximo 5 archivos viejos.
archivo = RotatingFileHandler('etl.log', maxBytes=10_000_000, backupCount=5)
archivo.setLevel(logging.DEBUG)          # al archivo le mandamos hasta DEBUG (mas detalle)
archivo.setFormatter(fmt)

# 3) Handler de ARCHIVO rotado por TIEMPO: crea un archivo nuevo cada medianoche
#    y conserva 30 archivos diarios anteriores.
diario = TimedRotatingFileHandler('etl_daily.log', when='midnight', backupCount=30)
diario.setLevel(logging.INFO)
diario.setFormatter(fmt)

# Conectar los 3 handlers al MISMO logger: cada mensaje viaja a los 3 destinos
log.addHandler(consola)
log.addHandler(archivo)
log.addHandler(diario)

log.info('Pipeline arranco')                              # llega a los 3 (todos aceptan INFO)
log.debug('Solo aparecera en archivo, no en consola')     # consola lo descarta (nivel INFO), archivo lo guarda (nivel DEBUG)
