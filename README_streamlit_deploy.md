# App web de planillas de fichajes

## Archivos del proyecto
- `app.py`
- `planilla_fichajes_universal_legajo.py`
- `requirements.txt`

## Cómo publicarla con un link

### Opción simple con Streamlit Community Cloud
1. Crear un repositorio en GitHub.
2. Subir estos 3 archivos al repositorio.
3. Entrar a Streamlit Community Cloud.
4. Elegir **New app**.
5. Seleccionar el repositorio.
6. Indicar que el archivo principal es `app.py`.
7. Publicar.

La plataforma te va a dar una URL para compartir.

## Uso para el usuario final
1. Abrir el link.
2. Subir los 2 archivos Excel de la obra.
3. Hacer clic en **Procesar archivos**.
4. Descargar el Excel final.

## Recomendaciones
- Mantener el archivo `planilla_fichajes_universal_legajo.py` junto a `app.py`.
- Si una obra genera más de un mes de salida, la app entrega un `.zip` con todos los archivos.
- Las hojas auxiliares del Excel final siguen sirviendo para revisar coincidencias dudosas o incidencias.

## Ejecución local
```bash
pip install -r requirements.txt
streamlit run app.py
```
