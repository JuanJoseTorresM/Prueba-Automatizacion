# Estructura del proytecto

recaptcha_v2/
├─ app.py
├─ forms.py                  # manejo del formulario de entrada con CSRF
├─ requirements.txt          # instalaciones
├─ .env                      # claves reCAPTCHA (pública/privada)
├─ templates/
│  ├─ base.html
│  └─ index.html             # usa form.csrf_token y form.recaptcha
└─ static/
   └─ css/custom.css




# Pasos para correr el proyecto

- 1. Crear y activar entorno virtual:
python -m venv .venv
.\.venv\Scripts\Activate.ps1

- 2. Instalar dependencias:
pip install -r requirements.txt

- 3. Crear un archivo `.env` con las claves necesarias:
  - FLASK_SECRET_KEY=clave_segura
  - WTF_CSRF_SECRET_KEY=otra_clave_segura
  - RECAPTCHA_SITE_KEY=tu_clave_publica
  - RECAPTCHA_SECRET_KEY=tu_clave_privada
  - SESSION_COOKIE_SECURE=false
  - SESSION_LIFETIME_MINUTES=30

- 4. Ejecutar la aplicación:
python app.py

- 5. Verificar el estado de la app:
  - Abre `http://localhost:8095/healthz`

- 6. Ejecutar las pruebas automáticas:
pytest

-------------------------


