# Filter custom que enmascara datos sensibles (passwords, API keys, RUTs) ANTES de loggear.

import logging
import re   # expresiones regulares para detectar patrones sensibles

# Setup minimo de un logger de prueba
log = logging.getLogger('demo')
log.setLevel(logging.INFO)
h = logging.StreamHandler()
h.setFormatter(logging.Formatter('%(levelname)s | %(message)s'))
log.addHandler(h)


# logging.Filter es la API estandar para INSPECCIONAR y MODIFICAR records
# antes de que lleguen a los handlers.
class SanitizeFilter(logging.Filter):
    """Reemplaza patrones sensibles antes de loggear."""

    # Lista de (regex compilado, texto de reemplazo)
    PATTERNS = [
        (re.compile(r'password=\S+', re.I), 'password=***'),                # password=cualquier-cosa -> password=***
        (re.compile(r'\b[A-Z0-9]{20,}\b'), '***KEY***'),                    # bloques largos en MAYUS+digitos = AWS access keys
        (re.compile(r'\d{1,2}[.-]\d{3}[.-]\d{3}[-]?\w'), '***RUT***'),      # formato RUT chileno: 12.345.678-9
    ]

    # filter() se llama por cada log record. Si retorna True, el record pasa;
    # si retorna False, se descarta. Aqui SIEMPRE retorna True (no descartamos),
    # solo modificamos el mensaje.
    def filter(self, record):
        msg = record.getMessage()                  # obtiene el mensaje ya con args interpolados
        for pat, repl in self.PATTERNS:
            msg = pat.sub(repl, msg)                # reemplaza cada patron por su mascara
        record.msg = msg                            # sobreescribe el mensaje en el record
        record.args = ()                            # limpia args (ya estan dentro de msg)
        return True                                 # deja pasar el record


log.addFilter(SanitizeFilter())   # registra el filter en el logger

# Pruebas: los datos sensibles NO deberian aparecer en la salida
log.info('Conectando con password=supersecreto123')   # -> "...password=***"
log.info('AWS_KEY=AKIAIOSFODNN7EXAMPLE en uso')        # -> "...***KEY*** en uso"
log.info('Usuario con RUT 12.345.678-9 procesado')     # -> "...RUT ***RUT*** procesado"
