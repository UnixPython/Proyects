import logging
import sqlite3
import time
import traceback
import struct
from functools import wraps

# class checker
class CheckerBug(Exception):
    pass

logger = logging.getLogger(__name__)

infos = logging.FileHandler("infos.log")
warms = logging.FileHandler("warms.log")
errors = logging.FileHandler("errors.log")
crit = logging.FileHandler("critical.log")
verbose = logging.FileHandler("debug.log")

infos.setLevel(logging.INFO)
warms.setLevel(logging.WARNING)
errors.setLevel(logging.ERROR)
crit.setLevel(logging.CRITICAL)
verbose.setLevel(logging.DEBUG)

logger.addHandler(infos)
logger.addHandler(warms)
logger.addHandler(errors)
logger.addHandler(crit)
logger.addHandler(verbose)

# SQLITE register
def register():
    with sqlite3.connect("leak_cryptoerr.db") as db:
        cursor = db.cursor()
        errors = """
            CREATE TABLE IF NOT EXISTS errors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                module TEXT NOT NULL,
                message TEXT NOT NULL,
                code INTEGER
            )                                                                                                                                         """
        cursor.execute(errors)
        db.commit()

    print("Archive: [leak_cryptoerr.db] created successfully!")
    logger.info("Archive leak_cryptoerr.db created.")

def base(func):
    """Decorator Debugger post quantum crypto"""
    @wraps(func)
    def test(*args, **kwargs):
        try:
            start = time.perf_counter_ns()
            result = func(*args, **kwargs)
            elapsed = time.perf_counter_ns() - start
            print("Se iniciará la busqueda de bugs.")
            logger.info("Tiempo de ejecución: %d ns — %s", elapsed, func.__name__)
            logger.info("Se inició con exito: %s", func.__name__)
            print(f"line: {func.__name__}")
            print("Variables: ", locals())
            return result

        except ValueError as exc:
            logger.error("Parámetro inválido en %s: %s", func.__name__, exc)
            raise CheckerBug(f"Fallo detectado en {func.__name__}: {exc}") from exc

        except (TypeError, struct.error) as exc:
            logger.error("Error de serialización/tipo en %s: %s", func.__name__, exc)
            raise CheckerBug(f"Fallo detectado en {func.__name__}: {exc}") from exc

        except Exception as exc:
            text_error = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
            tb = exc.__traceback__
            last_frame = traceback.extract_tb(tb)[-1]
            print(f"line: {last_frame.name} - {last_frame.lineno}")
            raise CheckerBug(f"Fallo detectado en {text_error}") from exc
