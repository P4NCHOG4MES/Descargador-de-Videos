const formulario = document.getElementById("form-url");
const inputUrl = document.getElementById("url");
const botonAnalizar = document.getElementById("boton-analizar");
const resultado = document.getElementById("resultado");
const miniatura = document.getElementById("miniatura");
const titulo = document.getElementById("titulo");
const estado = document.getElementById("estado");
const botonesDescarga = document.querySelectorAll("[data-tipo]");

// ---------- Utilidades ----------
function mostrarEstado(texto, esError = false) {
    estado.textContent = texto;
    estado.className = esError ? "error" : "";
}

function ocupado(activo) {
    botonAnalizar.disabled = activo;
    botonesDescarga.forEach((boton) => (boton.disabled = activo));
}

async function enviar(ruta, datos) {
    const respuesta = await fetch(ruta, { method: "POST", body: datos });
    if (!respuesta.ok) {
        const error = await respuesta.json().catch(() => ({}));
        throw new Error(error.error || "Ocurrió un error en el servidor.");
    }
    return respuesta;
}

function nombreDeArchivo(respuesta) {
    const cabecera = respuesta.headers.get("Content-Disposition") || "";
    const coincidencia = cabecera.match(/filename\*?=(?:UTF-8'')?"?([^";]+)"?/i);
    return coincidencia ? decodeURIComponent(coincidencia[1]) : "descarga";
}

// ---------- Analizar ----------
formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    resultado.classList.add("hidden");
    mostrarEstado("Analizando...");
    ocupado(true);
    try {
        const respuesta = await enviar("/analyze", new FormData(formulario));
        const datos = await respuesta.json();
        titulo.textContent = datos.title;
        miniatura.src = datos.thumbnail || "";
        miniatura.classList.toggle("hidden", !datos.thumbnail);
        resultado.classList.remove("hidden");
        mostrarEstado("");
    } catch (error) {
        mostrarEstado(error.message, true);
    } finally {
        ocupado(false);
    }
});

// ---------- Descargar ----------
botonesDescarga.forEach((boton) => {
    boton.addEventListener("click", async () => {
        const datos = new FormData(formulario);
        datos.append("type", boton.dataset.tipo);
        mostrarEstado("Descargando, esto puede tardar...");
        ocupado(true);
        try {
            const respuesta = await enviar("/download", datos);
            const enlace = document.createElement("a");
            enlace.href = URL.createObjectURL(await respuesta.blob());
            enlace.download = nombreDeArchivo(respuesta);
            enlace.click();
            URL.revokeObjectURL(enlace.href);
            mostrarEstado("Descarga lista.");
        } catch (error) {
            mostrarEstado(error.message, true);
        } finally {
            ocupado(false);
        }
    });
});
