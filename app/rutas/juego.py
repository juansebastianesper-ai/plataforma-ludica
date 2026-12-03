"""Endpoints de la API para jugar actividades y registrar intentos."""

from fastapi import APIRouter, HTTPException, status

from app.esquemas import (
    ActividadJuegoRespuesta,
    IntentoCrear,
    IntentoRespuesta,
    RespuestaPreguntaEnviar,
    RespuestaPreguntaResultado,
)
from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import juego as servicio_juego
from app.servicios.mecanica import progreso

router = APIRouter(tags=["Juego"])


@router.get("/api/progreso")
def obtener_progreso(nino: NinoDep, sesion: SesionDep) -> dict:
    """Devuelve los niveles abiertos para el niño autenticado."""
    return progreso(sesion, nino.id)


@router.get("/api/actividades/{actividad_id}/jugar", response_model=ActividadJuegoRespuesta)
def jugar_actividad(
    actividad_id: int,
    nino: NinoDep,
    sesion: SesionDep,
) -> ActividadJuegoRespuesta:
    """Devuelve las preguntas de una actividad sin revelar las respuestas correctas."""
    actividad = servicio_juego.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    return actividad


@router.post(
    "/api/actividades/{actividad_id}/respuestas",
    response_model=RespuestaPreguntaResultado,
)
def responder_pregunta(
    actividad_id: int,
    datos: RespuestaPreguntaEnviar,
    nino: NinoDep,
    sesion: SesionDep,
) -> RespuestaPreguntaResultado:
    """Verifica una respuesta en el servidor y entrega retroalimentación inmediata."""
    resultado = servicio_juego.evaluar_respuesta(
        sesion, actividad_id, datos.pregunta_id, datos.respuesta
    )
    if resultado is None:
        raise HTTPException(status_code=404, detail="Pregunta no encontrada en la actividad")
    return resultado


@router.post(
    "/api/intentos",
    response_model=IntentoRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def registrar_intento(
    datos: IntentoCrear,
    nino: NinoDep,
    sesion: SesionDep,
) -> IntentoRespuesta:
    """Registra el intento terminado por el niño en sesión."""
    intento = servicio_juego.registrar_intento(sesion, nino.id, datos)
    if intento is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    return intento
