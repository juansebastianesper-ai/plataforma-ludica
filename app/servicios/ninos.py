"""Regla de negocio del ingreso y la sesión de los niños."""

from sqlmodel import Session, select

from app.esquemas import AVATARES_OFICIALES
from app.modelos import Clase, Nino

NOMBRES_AVATARES: dict[str, str] = {
    "colibri": "Colibrí",
    "tortuga": "Tortuga",
    "delfin": "Delfín",
    "jaguar": "Jaguar",
    "buho": "Búho",
    "rana": "Rana",
}


def buscar_clase_por_codigo(sesion: Session, codigo: str) -> Clase | None:
    """Devuelve la clase correspondiente al código normalizado o None."""
    codigo_normalizado = codigo.strip().upper()
    if not codigo_normalizado:
        return None
    return sesion.exec(select(Clase).where(Clase.codigo == codigo_normalizado)).first()


def listar_ninos_de_clase(sesion: Session, codigo: str) -> list[Nino] | None:
    """Lista los niños de la clase ordenados por id, o None si el código no existe."""
    clase = buscar_clase_por_codigo(sesion, codigo)
    if clase is None:
        return None
    return list(
        sesion.exec(select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)).all()
    )


def ingresar_nino(
    sesion: Session, codigo: str, nino_id: int, avatar: str
) -> Nino | None:
    """Valida clase y pertenencia del niño, actualiza su avatar y lo devuelve."""
    if avatar not in AVATARES_OFICIALES:
        raise ValueError("Avatar no válido")
    clase = buscar_clase_por_codigo(sesion, codigo)
    if clase is None:
        return None
    nino = sesion.get(Nino, nino_id)
    if nino is None or nino.clase_id != clase.id:
        return None
    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return nino
