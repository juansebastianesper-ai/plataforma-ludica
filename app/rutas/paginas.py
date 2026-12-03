"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.esquemas import AVATARES_OFICIALES
from app.modelos import Actividad, Nino
from app.rutas.dependencias import SesionDep
from app.servicios import actividades as servicio_actividades
from app.servicios import ninos as servicio_ninos
from app.servicios.docentes import autenticar
from app.servicios.mecanica import niveles_abiertos
from app.servicios.reporte import reporte

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


def _avatares_para_plantilla() -> list[dict[str, str]]:
    return [
        {"clave": clave, "nombre": servicio_ninos.NOMBRES_AVATARES[clave]}
        for clave in AVATARES_OFICIALES
    ]


def _nino_en_sesion(request: Request, sesion: SesionDep) -> Nino | None:
    nino_id = request.session.get("nino_id")
    if nino_id is None:
        return None
    nino = sesion.get(Nino, nino_id)
    if nino is None:
        request.session.pop("nino_id", None)
    return nino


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


@router.get("/docente/ingreso", response_class=HTMLResponse)
def pagina_ingreso_docente(request: Request):
    return plantillas.TemplateResponse(
        request,
        "docente_ingreso.html",
        {"error": None},
    )


@router.post("/docente/ingreso", response_class=HTMLResponse)
def procesar_ingreso_docente(
    request: Request,
    sesion: SesionDep,
    usuario: Annotated[str, Form()],
    contrasena: Annotated[str, Form()],
):
    docente = autenticar(sesion, usuario, contrasena)
    if docente is None:
        return plantillas.TemplateResponse(
            request,
            "docente_ingreso.html",
            {"error": "Usuario o contraseña incorrectos."},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    request.session["docente_id"] = docente.id
    return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)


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


@router.get("/juego", response_class=HTMLResponse)
def pagina_juego(request: Request, sesion: SesionDep):
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividades = servicio_actividades.listar_actividades(sesion)
    niveles = set(niveles_abiertos(sesion, nino.id))
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {
            "nino": nino,
            "actividades": actividades,
            "niveles_abiertos": niveles,
        },
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pagina_jugar_actividad(request: Request, actividad_id: int, sesion: SesionDep):
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    if actividad.orden not in set(niveles_abiertos(sesion, nino.id)):
        return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)
    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {
            "nino": nino,
            "actividad": actividad,
        },
    )


@router.post("/salir")
def salir_nino(request: Request):
    request.session.pop("nino_id", None)
    return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/docente/reporte", response_class=HTMLResponse)
def pagina_reporte(
    request: Request,
    sesion: SesionDep,
    alias: str | None = None,
):
    if request.session.get("docente_id") is None:
        return RedirectResponse(
            url="/docente/ingreso",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {
            "filas": reporte(sesion, alias),
            "alias": alias or "",
        },
    )


@router.post("/docente/salir")
def salir_docente(request: Request):
    request.session.pop("docente_id", None)
    return RedirectResponse(
        url="/docente/ingreso",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
