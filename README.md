# Acompaña Salud

Prototipo académico de apoyo a la adherencia terapéutica en personas con diabetes mellitus tipo 2 e hipertensión arterial.

## Funciones
- Registro de participantes con confirmación de consentimiento.
- Registro de medicamentos y horarios prescritos.
- Registro diario de tomas.
- Registro de citas.
- Material educativo básico.
- Panel de seguimiento con indicadores y registro de barreras.

## Ejecutar en tu computadora
1. Instala Python 3.10 o superior.
2. Abre una terminal dentro de esta carpeta.
3. Instala dependencias: `pip install -r requirements.txt`
4. Ejecuta: `streamlit run app.py`
5. Abre la dirección local que aparece en la terminal.

## Publicar con GitHub y Streamlit Community Cloud
1. Crea una cuenta en GitHub.
2. Crea un repositorio nuevo llamado `acompanha-salud`.
3. Sube `app.py`, `requirements.txt` y `README.md`.
4. Entra a https://share.streamlit.io/ e inicia sesión con GitHub.
5. Selecciona **Create app**, elige el repositorio, la rama `main` y el archivo `app.py`.
6. Pulsa **Deploy**. Streamlit generará un enlace para compartir.

## Importante: privacidad y alcance
Este proyecto es un prototipo educativo. Los archivos CSV se guardan localmente en la instancia donde se ejecuta la app y no constituyen una base de datos clínica segura. En despliegues gratuitos, los archivos locales pueden no ser persistentes. No introduzcas datos personales ni clínicos reales. Para un piloto real se necesita consentimiento informado, controles de acceso, almacenamiento seguro, política de privacidad y revisión institucional. La app no envía SMS ni llamadas automáticamente; esa función requiere integrar un proveedor externo. Nunca debe modificar dosis ni sustituir la atención profesional.
