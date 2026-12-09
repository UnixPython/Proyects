"""Modulo para guardar, cargar y convertir mensajes a Base64."""
import base64
import logging
from pathlib import Path 

logger = logging.getLogger(__name__)

def saves(mess: bytes, path: str) -> None:
    """Guarda bytes en un archivo."""
    try:
        Path(path).write_bytes(mess)
        print(f"Guardado en {path}")
    except (ValueError, TypeError, OSError) as e:
        print(f"Error al guardar: {e}")
        logger.error(f"Error al guardar: {e}")

def loads(path: str) -> bytes:
    """Carga bytes desde un archivo."""
    try:
        return Path(path).read_bytes()
    except (FileNotFoundError, OSError) as e:
        print(f"Error al cargar: {e}")
        return b""

def to_base64(mess: bytes) -> str:
    """Convierte bytes a texto Base64."""
    # mess es bytes, lo pasamos a base64 y luego a str
    return base64.b64encode(mess).decode("utf-8")

def from_base64(encoded: str) -> bytes:
    """Convierte texto Base64 a bytes."""
    # encoded es str, lo pasamos a bytes y luego lo decodificamos
    return base64.b64decode(encoded.encode("utf-8"))

