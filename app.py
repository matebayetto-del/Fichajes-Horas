from __future__ import annotations

import io
import os
import zipfile
import tempfile
from pathlib import Path
from contextlib import contextmanager

import streamlit as st

import planilla_fichajes_universal_legajo as motor


APP_TITLE = "INMAC · Procesador de fichajes"
APP_SUBTITLE = "Subí la planilla base y el archivo de fichadas. La app detecta ambos Excel, procesa la información y devuelve la planilla final lista para descargar."
LOGO_CANDIDATES = [
    Path(__file__).with_name("logo_inmac.jpg"),
    Path(__file__).with_name("logo_inmac.png"),
    Path(__file__).with_name("1752331823055.jpg"),
]


st.set_page_config(
    page_title="INMAC | Fichajes",
    page_icon="🏗️",
    layout="centered",
)


@contextmanager
def temp_chdir(path: Path):
    anterior = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(anterior)


def guardar_upload(uploaded_file, destino: Path) -> Path:
    ruta = destino / uploaded_file.name
    ruta.write_bytes(uploaded_file.getbuffer())
    return ruta


def resumen_diagnostico(diagnostico: list[dict]) -> list[dict]:
    salida = []
    for item in diagnostico:
        salida.append(
            {
                "Archivo": Path(item["path"]).name,
                "Score planilla": item["score_planilla"],
                "Score fichajes": item["score_fichajes"],
            }
        )
    return salida


def procesar_desde_streamlit(uploads: list, usar_feriados_argentina: bool = True):
    if len(uploads) < 2:
        raise ValueError("Tenés que subir los 2 archivos Excel.")

    with tempfile.TemporaryDirectory() as tmpdir:
        carpeta = Path(tmpdir)
        rutas = [guardar_upload(u, carpeta) for u in uploads]

        archivo_planilla, archivo_fichajes, diagnostico = motor.detectar_archivos([str(p) for p in rutas])

        if usar_feriados_argentina:
            motor.PAIS_FERIADOS = "AR"
            motor.SUBDIV_FERIADOS = None

        with temp_chdir(carpeta):
            nombres_salida = motor.procesar_archivos(
                archivo_planilla=archivo_planilla,
                archivo_fichajes=archivo_fichajes,
                descargar_en_colab=False,
            )

        salidas = [carpeta / nombre for nombre in nombres_salida]
        blobs = {archivo.name: archivo.read_bytes() for archivo in salidas}

        return {
            "archivo_planilla": Path(archivo_planilla).name,
            "archivo_fichajes": Path(archivo_fichajes).name,
            "diagnostico": resumen_diagnostico(diagnostico),
            "salidas": blobs,
        }


def cargar_logo() -> Path | None:
    for candidato in LOGO_CANDIDATES:
        if candidato.exists():
            return candidato
    return None


def render_branding() -> None:
    st.markdown(
        """
        <style>
            .main .block-container {
                padding-top: 2rem;
                padding-bottom: 2rem;
                max-width: 920px;
            }
            .brand-card {
                border: 1px solid rgba(49, 51, 63, 0.18);
                border-radius: 18px;
                padding: 1.2rem 1.2rem 1rem 1.2rem;
                margin-bottom: 1rem;
                background: linear-gradient(180deg, rgba(255,255,255,1) 0%, rgba(248,249,251,1) 100%);
            }
            .brand-kicker {
                color: #7A7F87;
                font-size: 0.9rem;
                font-weight: 600;
                margin-bottom: 0.2rem;
                letter-spacing: 0.02em;
                text-transform: uppercase;
            }
            .brand-title {
                color: #111827;
                font-size: 2rem;
                line-height: 1.1;
                font-weight: 800;
                margin: 0;
            }
            .brand-subtitle {
                color: #4B5563;
                margin-top: 0.65rem;
                font-size: 1rem;
            }
            .mini-help {
                color: #4B5563;
                font-size: 0.95rem;
            }
            .step-box {
                border: 1px dashed rgba(49, 51, 63, 0.25);
                border-radius: 14px;
                padding: 0.85rem 1rem;
                height: 100%;
                background: rgba(249, 250, 251, 0.7);
            }
            .step-title {
                font-size: 1rem;
                font-weight: 700;
                margin-bottom: 0.2rem;
            }
            .step-text {
                color: #4B5563;
                font-size: 0.92rem;
                line-height: 1.4;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    logo = cargar_logo()
    with st.container():
        col_logo, col_text = st.columns([1, 3])
        with col_logo:
            if logo is not None:
                st.image(str(logo), use_container_width=True)
        with col_text:
            st.markdown(
                f"""
                <div class="brand-card">
                    <div class="brand-kicker">Ingeniería y Arquitectura</div>
                    <h1 class="brand-title">{APP_TITLE}</h1>
                    <div class="brand-subtitle">{APP_SUBTITLE}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_steps() -> None:
    st.markdown("### Cómo usarlo")
    c1, c2, c3 = st.columns(3)
    pasos = [
        ("1. Subir archivos", "Cargá el Excel de fichadas y la planilla base de la obra."),
        ("2. Procesar", "La app detecta qué archivo es cada uno y actualiza la planilla según el mes."),
        ("3. Descargar", "Bajá el Excel final listo para revisión o entrega."),
    ]
    for col, (titulo, texto) in zip([c1, c2, c3], pasos):
        with col:
            st.markdown(
                f"""
                <div class="step-box">
                    <div class="step-title">{titulo}</div>
                    <div class="step-text">{texto}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


render_branding()
render_steps()

with st.container(border=True):
    st.subheader("Cargar archivos")
    st.markdown(
        '<div class="mini-help">No hace falta renombrar los archivos. La app intenta detectar automáticamente cuál corresponde a fichadas y cuál es la planilla base.</div>',
        unsafe_allow_html=True,
    )

    archivos = st.file_uploader(
        "Seleccioná los 2 archivos Excel",
        type=["xls", "xlsx", "xlsm", "xltx", "xltm"],
        accept_multiple_files=True,
        help="Podés arrastrarlos o buscarlos manualmente desde tu equipo.",
    )

    col1, col2 = st.columns([1, 1])
    with col1:
        usar_feriados_argentina = st.checkbox("Considerar feriados de Argentina", value=True)
    with col2:
        st.write("")
        st.write("")
        procesar = st.button("Procesar archivos", type="primary", use_container_width=True)

if archivos:
    with st.container(border=True):
        st.subheader("Archivos cargados")
        for archivo in archivos:
            st.write(f"• {archivo.name}")

if procesar:
    try:
        if not archivos or len(archivos) < 2:
            st.error("Subí ambos archivos antes de procesar.")
        else:
            with st.spinner("Procesando planillas. Esto puede tardar unos segundos..."):
                resultado = procesar_desde_streamlit(archivos, usar_feriados_argentina)

            st.success("Proceso completado correctamente.")

            with st.container(border=True):
                st.subheader("Detección automática")
                st.write(f"**Planilla base detectada:** {resultado['archivo_planilla']}")
                st.write(f"**Archivo de fichadas detectado:** {resultado['archivo_fichajes']}")
                st.dataframe(resultado["diagnostico"], use_container_width=True, hide_index=True)

            with st.container(border=True):
                st.subheader("Descargar resultado")
                salidas = resultado["salidas"]
                nombres = list(salidas.keys())

                if len(nombres) == 1:
                    nombre = nombres[0]
                    st.download_button(
                        label="Descargar planilla procesada",
                        data=salidas[nombre],
                        file_name=nombre,
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True,
                    )
                    st.caption(nombre)
                else:
                    zip_bytes = io.BytesIO()
                    with zipfile.ZipFile(zip_bytes, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
                        for nombre, contenido in salidas.items():
                            zf.writestr(nombre, contenido)
                    zip_bytes.seek(0)

                    st.download_button(
                        label="Descargar resultados (.zip)",
                        data=zip_bytes.getvalue(),
                        file_name="planillas_procesadas.zip",
                        mime="application/zip",
                        use_container_width=True,
                    )

                    st.caption("Se generó un archivo ZIP porque hubo más de una salida.")
                    for nombre in nombres:
                        st.write(f"• {nombre}")

            with st.expander("Ayuda si hay operarios sin identificar"):
                st.write(
                    "El motor intenta emparejar por nombre y también por legajo. Si alguna coincidencia queda dudosa, "
                    "el archivo de salida conserva hojas auxiliares para revisión manual."
                )

    except Exception as e:
        st.error(f"No se pudo completar el proceso: {e}")

with st.expander("Qué hace esta app"):
    st.write(
        "Detecta automáticamente cuál Excel es la planilla base y cuál corresponde a fichajes, "
        "ubica el mes según las fechas cargadas, adapta la planilla al calendario real y genera el archivo final listo para descargar."
    )
