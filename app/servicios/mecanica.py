"""Regla de desbloqueo de niveles basada en el mejor intento."""

from sqlmodel import Session, select

from app.modelos import Actividad, Intento

UMBRAL_DESBLOQUEO = 80


def niveles_abiertos(sesion: Session, nino_id: int) -> list[int]:
    """Devuelve los niveles abiertos sin volver a cerrar niveles alcanzados."""
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden)).all()
    if not actividades:
        return []

    abiertos = {actividades[0].orden}
    for actividad in actividades[:-1]:
        intentos = sesion.exec(
            select(Intento).where(
                Intento.nino_id == nino_id,
                Intento.actividad_id == actividad.id,
            )
        ).all()
        mejor_porcentaje = max(
            (
                round(intento.aciertos * 100 / intento.total)
                for intento in intentos
            ),
            default=0,
        )
        if mejor_porcentaje >= UMBRAL_DESBLOQUEO:
            siguiente = actividades[actividades.index(actividad) + 1]
            abiertos.add(siguiente.orden)

    return [orden for orden in sorted(abiertos)]


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Mantiene el cálculo de niveles desacoplado del registro de intentos."""


def progreso(sesion: Session, nino_id: int) -> dict:
    """Construye el progreso visible para el niño."""
    return {"niveles_abiertos": niveles_abiertos(sesion, nino_id)}
