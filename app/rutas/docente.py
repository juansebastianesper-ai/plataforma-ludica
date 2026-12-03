"""Acceso y operaciones reservadas al docente."""

from fastapi import APIRouter, HTTPException, Request, status

from app.rutas.dependencias import DocenteDep, SesionDep
from app.servicios.docentes import autenticar

router = APIRouter(tags=["Docente"])


@router.post("/api/docente/ingreso")
def ingresar_docente(
    request: Request,
    datos: dict,
    sesion: SesionDep,
) -> dict:
    usuario = str(datos.get("usuario", ""))
    contrasena = str(datos.get("contrasena", ""))
    docente = autenticar(sesion, usuario, contrasena)
    if docente is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    request.session["docente_id"] = docente.id
    return {"usuario": docente.usuario}


@router.post("/api/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir_docente(request: Request, docente: DocenteDep) -> None:
    request.session.pop("docente_id", None)
