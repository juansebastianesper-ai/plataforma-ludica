"""Dependencias compartidas para las rutas de la aplicación."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Nino

SesionDep = Annotated[Session, Depends(obtener_sesion)]


def nino_actual(request: Request, sesion: SesionDep) -> Nino:
    """Devuelve el niño autenticado en la sesión o responde 401."""
    nino_id = request.session.get("nino_id")
    if nino_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión de niño no iniciada",
        )
    nino = sesion.get(Nino, nino_id)
    if nino is None:
        request.session.pop("nino_id", None)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión de niño no válida",
        )
    return nino


NinoDep = Annotated[Nino, Depends(nino_actual)]
