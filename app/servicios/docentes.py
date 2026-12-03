"""Regla de negocio para cuentas docentes."""

from sqlmodel import Session, select

from app.modelos import Docente
from app.servicios.seguridad import generar_hash, verificar_contrasena


def crear_docente(sesion: Session, usuario: str, contrasena: str) -> Docente:
    """Crea una cuenta docente o devuelve la existente."""
    existente = sesion.exec(select(Docente).where(Docente.usuario == usuario)).first()
    if existente is not None:
        return existente
    docente = Docente(
        usuario=usuario,
        hash_contrasena=generar_hash(contrasena),
    )
    sesion.add(docente)
    sesion.commit()
    sesion.refresh(docente)
    return docente


def autenticar(sesion: Session, usuario: str, contrasena: str) -> Docente | None:
    """Devuelve el docente si las credenciales son válidas."""
    docente = sesion.exec(select(Docente).where(Docente.usuario == usuario)).first()
    if docente is None:
        return None
    if not verificar_contrasena(contrasena, docente.hash_contrasena):
        return None
    return docente
