document.addEventListener("DOMContentLoaded", () => {
  const zona = document.getElementById("zona-juego");
  if (!zona) return;

  const actividadId = Number(zona.dataset.actividadId);
  const nivelActual = Number(zona.dataset.nivelActual || 0);
  let preguntas = [];
  let indiceActual = 0;
  let aciertos = 0;
  let inicioMs = Date.now();

  async function iniciar() {
    try {
      const respuesta = await fetch(`/api/actividades/${actividadId}/jugar`);
      if (respuesta.status === 401) {
        window.location.href = "/entrar";
        return;
      }
      if (!respuesta.ok) {
        zona.innerHTML = '<p class="aviso aviso-error">No se pudo cargar la actividad.</p>';
        return;
      }
      const datos = await respuesta.json();
      preguntas = datos.preguntas || [];
      if (preguntas.length === 0) {
        zona.innerHTML = "<p>Esta actividad no tiene preguntas todavía.</p>";
        return;
      }
      inicioMs = Date.now();
      mostrarPregunta();
    } catch {
      zona.innerHTML = '<p class="aviso aviso-error">Error de conexión al cargar el juego.</p>';
    }
  }

  function mostrarPregunta() {
    const pregunta = preguntas[indiceActual];
    zona.innerHTML = "";

    const progreso = document.createElement("p");
    progreso.className = "subtitulo";
    progreso.textContent = `Pregunta ${indiceActual + 1} de ${preguntas.length}`;
    zona.appendChild(progreso);

    const enunciado = document.createElement("h2");
    enunciado.className = "enunciado-pregunta";
    enunciado.textContent = pregunta.enunciado;
    zona.appendChild(enunciado);

    const lista = document.createElement("div");
    lista.className = "lista-opciones";
    zona.appendChild(lista);

    const retroalimentacion = document.createElement("div");
    retroalimentacion.className = "retroalimentacion";
    zona.appendChild(retroalimentacion);

    pregunta.opciones.forEach((opcion) => {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "boton boton-opcion";
      boton.textContent = opcion;
      boton.addEventListener("click", () =>
        enviarRespuesta(pregunta.id, opcion, boton, lista, retroalimentacion)
      );
      lista.appendChild(boton);
    });
  }

  async function enviarRespuesta(preguntaId, opcion, botonElegido, lista, retroalimentacion) {
    const botones = lista.querySelectorAll("button");
    botones.forEach((b) => {
      b.disabled = true;
    });

    try {
      const respuesta = await fetch(`/api/actividades/${actividadId}/respuestas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pregunta_id: preguntaId, respuesta: opcion }),
      });
      if (!respuesta.ok) {
        retroalimentacion.innerHTML =
          '<p class="aviso aviso-error">No se pudo verificar la respuesta.</p>';
        return;
      }
      const resultado = await respuesta.json();
      if (resultado.correcta) {
        aciertos += 1;
        botonElegido.classList.add("opcion-correcta");
        retroalimentacion.innerHTML = '<p class="aviso aviso-exito">¡Muy bien!</p>';
      } else {
        botonElegido.classList.add("opcion-incorrecta");
        const aviso = document.createElement("p");
        aviso.className = "aviso aviso-error";
        aviso.textContent = `La respuesta correcta es: ${resultado.respuesta_correcta}`;
        retroalimentacion.appendChild(aviso);
      }

      const botonSiguiente = document.createElement("button");
      botonSiguiente.type = "button";
      botonSiguiente.className = "boton boton-principal";
      const esUltima = indiceActual + 1 >= preguntas.length;
      botonSiguiente.textContent = esUltima ? "Terminar actividad" : "Siguiente pregunta";
      botonSiguiente.addEventListener("click", () => {
        if (esUltima) {
          finalizarActividad();
        } else {
          indiceActual += 1;
          mostrarPregunta();
        }
      });
      retroalimentacion.appendChild(botonSiguiente);
    } catch {
      retroalimentacion.innerHTML =
        '<p class="aviso aviso-error">Error de conexión al enviar la respuesta.</p>';
    }
  }

  async function finalizarActividad() {
    const duracionSegundos = Math.max(0, Math.round((Date.now() - inicioMs) / 1000));
    const total = preguntas.length;
    zona.innerHTML = "<p>Guardando tu resultado...</p>";

    try {
      const respuesta = await fetch("/api/intentos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          actividad_id: actividadId,
          aciertos,
          total,
          duracion_segundos: duracionSegundos,
        }),
      });
      if (!respuesta.ok) {
        zona.innerHTML = '<p class="aviso aviso-error">No se pudo guardar el intento.</p>';
        return;
      }
      const intento = await respuesta.json();
      zona.innerHTML = "";

      const titulo = document.createElement("h2");
      titulo.textContent = "¡Actividad completada!";
      zona.appendChild(titulo);

      const resumen = document.createElement("p");
      resumen.className = "aviso aviso-exito";
      resumen.textContent = `Lograste ${intento.aciertos} de ${intento.total} aciertos (${intento.porcentaje} %) en ${duracionSegundos} s.`;
      zona.appendChild(resumen);

      try {
        const progresoRespuesta = await fetch("/api/progreso");
        if (progresoRespuesta.ok) {
          const progreso = await progresoRespuesta.json();
          if (nivelActual > 0 && progreso.niveles_abiertos.includes(nivelActual + 1)) {
            const desbloqueo = document.createElement("p");
            desbloqueo.className = "aviso aviso-exito";
            desbloqueo.textContent = `¡Se abrió el nivel siguiente ${nivelActual + 1}!`;
            zona.appendChild(desbloqueo);
          }
        }
      } catch {
        // El progreso ya se calcula en el servidor.
      }

      const acciones = document.createElement("div");
      acciones.className = "enlaces";

      const volver = document.createElement("a");
      volver.className = "boton boton-principal";
      volver.href = "/juego";
      volver.textContent = "Volver a las actividades";
      acciones.appendChild(volver);

      const reintentar = document.createElement("button");
      reintentar.type = "button";
      reintentar.className = "boton";
      reintentar.textContent = "Intentar de nuevo";
      reintentar.addEventListener("click", () => window.location.reload());
      acciones.appendChild(reintentar);

      zona.appendChild(acciones);
    } catch {
      zona.innerHTML = '<p class="aviso aviso-error">Error al guardar tu resultado.</p>';
    }
  }

  iniciar();
});
