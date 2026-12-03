"""Funciones para proteger las contraseñas del docente."""

import hashlib
import hmac
import secrets


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2 con una sal aleatoria."""
    iteraciones = 600000
    sal = secrets.token_bytes(16)
    hash_bytes = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal,
        iteraciones,
    )
    return (
        f"pbkdf2_sha256${iteraciones}${sal.hex()}${hash_bytes.hex()}"
    )


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica una contraseña sin comparaciones dependientes del tiempo."""
    try:
        algoritmo, iteraciones_texto, sal_texto, hash_texto = hash_guardado.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        iteraciones = int(iteraciones_texto)
        sal = bytes.fromhex(sal_texto)
        hash_calculado = hashlib.pbkdf2_hmac(
            "sha256",
            contrasena.encode("utf-8"),
            sal,
            iteraciones,
        )
        return hmac.compare_digest(hash_calculado.hex(), hash_texto)
    except (ValueError, TypeError):
        return False
