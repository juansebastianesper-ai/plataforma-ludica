"""Esquemas de Pydantic que validan el cuerpo de las APIs."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, field_validator, model_validator

Titulo = Annotated[str, StringConstraints(min_length=1, strip_whitespace=True)]

AVATARES_OFICIALES: tuple[str, ...] = (
    "colibri",
    "tortuga",
    "delfin",
    "jaguar",
    "buho",
    "rana",
)
AvatarOficial = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


class PreguntaCrear(BaseModel):
    """Pregunta recibida al crear o actualizar una actividad."""

    enunciado: str = Field(min_length=1)
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str = Field(min_length=1)

    @field_validator("enunciado", "respuesta_correcta", mode="after")
    @classmethod
    def texto_no_vacio(cls, valor: str) -> str:
        if not valor.strip():
            raise ValueError("El texto no puede estar vacío")
        return valor.strip()

    @field_validator("opciones", mode="after")
    @classmethod
    def opciones_no_vacias(cls, valores: list[str]) -> list[str]:
        if any(not opcion.strip() for opcion in valores):
            raise ValueError("Las opciones no pueden estar vacías")
        return [opcion.strip() for opcion in valores]

    @model_validator(mode="after")
    def respuesta_entre_opciones(self):
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar entre las opciones")
        return self


class ActividadCrear(BaseModel):
    """Actividad recibida al crear o actualizar."""

    titulo: Titulo
    descripcion: str = ""
    orden: int
    preguntas: list[PreguntaCrear] = Field(min_length=5)


class PreguntaRespuesta(BaseModel):
    """Pregunta devuelta por la API, con su identificador."""

    id: int
    enunciado: str
    opciones: list[str]
    respuesta_correcta: str


class ActividadRespuesta(BaseModel):
    """Actividad devuelta por la API, con sus preguntas."""

    id: int
    titulo: str
    descripcion: str
    orden: int
    preguntas: list[PreguntaRespuesta]


class NinoRespuesta(BaseModel):
    """Datos públicos del niño devueltos por la API."""

    id: int
    alias: str
    avatar: str


class IngresoNino(BaseModel):
    """Datos enviados por el niño para iniciar sesión en una clase."""

    codigo: str = Field(min_length=1)
    nino_id: int
    avatar: AvatarOficial

    @field_validator("codigo", mode="after")
    @classmethod
    def normalizar_codigo(cls, valor: str) -> str:
        codigo = valor.strip().upper()
        if not codigo:
            raise ValueError("El código de la clase no puede estar vacío")
        return codigo


class PreguntaJuegoRespuesta(BaseModel):
    """Pregunta enviada al jugador sin revelar la respuesta correcta."""

    id: int
    enunciado: str
    opciones: list[str]


class ActividadJuegoRespuesta(BaseModel):
    """Actividad enviada al jugador para iniciar una partida."""

    id: int
    titulo: str
    descripcion: str
    preguntas: list[PreguntaJuegoRespuesta]


class RespuestaPreguntaEnviar(BaseModel):
    """Respuesta seleccionada por el niño para una pregunta."""

    pregunta_id: int
    respuesta: str


class RespuestaPreguntaResultado(BaseModel):
    """Resultado de verificar una respuesta en el servidor."""

    correcta: bool
    respuesta_correcta: str


class IntentoCrear(BaseModel):
    """Datos enviados al terminar una actividad completa."""

    actividad_id: int
    aciertos: int = Field(ge=0)
    total: int = Field(ge=1)
    duracion_segundos: int = Field(ge=0)

    @model_validator(mode="after")
    def aciertos_no_superan_total(self):
        if self.aciertos > self.total:
            raise ValueError("Los aciertos no pueden superar el total de preguntas")
        return self


class IntentoRespuesta(BaseModel):
    """Intento registrado para el niño en sesión."""

    id: int
    actividad_id: int
    aciertos: int
    total: int
    porcentaje: int
    fecha: datetime
