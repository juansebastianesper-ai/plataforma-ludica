"""Endpoints para el ingreso y la sesión de los niños."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import IngresoNino, NinoRespuesta
from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import ninos as servicio_ninos

router = APIRouter(tags=["Niños"])


@router.get("/api/clases/{codigo}/ninos", response_model=list[NinoRespuesta])
def listar_ninos_clase(codigo: str, sesion: SesionDep) -> list[NinoRespuesta]:
    """Devuelve los niños de una clase ordenados por id, o 404 si no existe."""
    ninos = servicio_ninos.listar_ninos_de_clase(sesion, codigo)
    if ninos is None:
        raise HTTPException(status_code=404, detail="Clase no encontrada")
    return [NinoRespuesta(id=n.id, alias=n.alias, avatar=n.avatar) for n in ninos]


@router.post("/api/ingreso", response_model=NinoRespuesta)
def ingreso_nino(
    datos: IngresoNino,
    request: Request,
    sesion: SesionDep,
) -> NinoRespuesta:
    """Guarda el avatar del niño y abre su sesión."""
    nino = servicio_ninos.ingresar_nino(sesion, datos.codigo, datos.nino_id, datos.avatar)
    if nino is None:
        raise HTTPException(
            status_code=404,
            detail="Clase o niño no encontrado en esa clase",
        )
    request.session["nino_id"] = nino.id
    return NinoRespuesta(id=nino.id, alias=nino.alias, avatar=nino.avatar)


@router.get("/api/yo", response_model=NinoRespuesta)
def quien_soy(nino: NinoDep) -> NinoRespuesta:
    """Devuelve el niño autenticado en la sesión actual."""
    return NinoRespuesta(id=nino.id, alias=nino.alias, avatar=nino.avatar)


@router.post("/api/salida", status_code=status.HTTP_204_NO_CONTENT)
def salida_nino(request: Request) -> Response:
    """Cierra la sesión del niño."""
    request.session.pop("nino_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
