"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.esquemas import AVATARES_OFICIALES
from app.rutas.dependencias import SesionDep
from app.servicios import ninos as servicio_ninos

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


def _avatares_para_plantilla() -> list[dict[str, str]]:
    return [
        {"clave": clave, "nombre": servicio_ninos.NOMBRES_AVATARES[clave]}
        for clave in AVATARES_OFICIALES
    ]


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/entrar", response_class=HTMLResponse)
def pagina_entrar(request: Request):
    return plantillas.TemplateResponse(
        request,
        "entrar.html",
        {"codigo": "", "error": None},
    )


@router.post("/entrar", response_class=HTMLResponse)
def enviar_codigo_clase(
    request: Request,
    codigo: Annotated[str, Form()],
):
    codigo_limpio = codigo.strip().upper()
    if not codigo_limpio:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"codigo": "", "error": "Escribe el código de tu clase para continuar."},
        )
    return RedirectResponse(
        url=f"/entrar/{codigo_limpio}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def pagina_entrar_clase(request: Request, codigo: str, sesion: SesionDep):
    codigo_limpio = codigo.strip().upper()
    ninos = servicio_ninos.listar_ninos_de_clase(sesion, codigo_limpio)
    if ninos is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {
                "codigo": codigo_limpio,
                "error": f"No encontramos ninguna clase con el código {codigo_limpio}.",
            },
        )
    return plantillas.TemplateResponse(
        request,
        "entrar_clase.html",
        {
            "codigo": codigo_limpio,
            "ninos": ninos,
            "avatares": _avatares_para_plantilla(),
            "error": None,
        },
    )


@router.post("/entrar/{codigo}", response_class=HTMLResponse)
def procesar_ingreso_nino(
    request: Request,
    codigo: str,
    sesion: SesionDep,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[str, Form()],
):
    codigo_limpio = codigo.strip().upper()
    ninos = servicio_ninos.listar_ninos_de_clase(sesion, codigo_limpio)
    if ninos is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {
                "codigo": codigo_limpio,
                "error": f"No encontramos ninguna clase con el código {codigo_limpio}.",
            },
        )
    try:
        nino = servicio_ninos.ingresar_nino(sesion, codigo_limpio, nino_id, avatar)
    except ValueError:
        nino = None

    if nino is None:
        return plantillas.TemplateResponse(
            request,
            "entrar_clase.html",
            {
                "codigo": codigo_limpio,
                "ninos": ninos,
                "avatares": _avatares_para_plantilla(),
                "error": "Elige tu alias y uno de los avatares disponibles.",
            },
        )

    request.session["nino_id"] = nino.id
    return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
