"""Construcción del reporte de progreso del curso."""

from sqlmodel import Session, select

from app.modelos import Intento, Nino


def reporte(sesion: Session, alias: str | None = None) -> list[dict]:
    """Devuelve una fila por niño con sus resultados acumulados."""
    consulta = select(Nino)
    if alias:
        consulta = consulta.where(Nino.alias.ilike(f"%{alias.strip()}%"))

    filas = []
    for nino in sesion.exec(consulta.order_by(Nino.alias)).all():
        intentos = sesion.exec(
            select(Intento).where(Intento.nino_id == nino.id)
        ).all()
        actividades = {intento.actividad_id for intento in intentos}
        filas.append(
            {
                "nino_id": nino.id,
                "alias": nino.alias,
                "avatar": nino.avatar,
                "intentos": len(intentos),
                "actividades_completadas": len(actividades),
                "tiempo_juego_segundos": sum(
                    intento.duracion_segundos for intento in intentos
                ),
            }
        )
    return filas
