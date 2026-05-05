# con estas librerías podemos crear la app, manejar sesiones, formularios y CSRF    
from flask import Flask, render_template, flash, redirect, url_for, session, request
# con dotenv cargamos las variables de entorno desde el archivo .env
from dotenv import load_dotenv
# para proteger formularios contra CSRF
from flask_wtf import CSRFProtect
# para manejar variables de entorno y funciones decoradoras
import logging
import os
from functools import wraps # para crear funciones decoradoras. wrasps mantiene el nombre y docstring de la función original
# importamos el formulario seguro desde forms.py
# nuestro formulario seguro con reCAPTCHA
from forms import SecureForm
from forms import CaptchaForm, SecureFormMath, SecureFormScramble, SecureFormSelect
import random

load_dotenv() # cargamos las variables de entorno desde el archivo .env

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "dev_secret_change_me"),
    WTF_CSRF_SECRET_KEY=os.getenv("WTF_CSRF_SECRET_KEY", "dev_csrf_change_me"),
    RECAPTCHA_PUBLIC_KEY=os.getenv("RECAPTCHA_SITE_KEY", ""),
    RECAPTCHA_PRIVATE_KEY=os.getenv("RECAPTCHA_SECRET_KEY", ""),
    RECAPTCHA_PARAMETERS={"hl": "es"},
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true",
)

csrf = CSRFProtect(app)

# -------- Protección de páginas verificadas ----------
def verified_required(view_func): # función decoradora para proteger rutas que requieren verificación
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        # Siempre requerir captcha para cambiar de ventana - limpiar verificación previa
        session.pop("verified", None)
        flash("Completa el captcha para acceder a esta página.", "warning")
        # si venimos de una URL protegida, la guardamos para volver luego
        session["next"] = request.path # con session["next"] guardamos la URL a la que se quería acceder
        # Redirigir a un captcha aleatorio
        captcha_routes = ["captcha_math", "captcha_scramble", "captcha_select"]
        random_captcha = random.choice(captcha_routes)
        return redirect(url_for(random_captcha))
    return wrapped
# -----------------------------------------------------


logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def build_payload(form):
    return {
        "nombre": form.nombre.data.strip(),
        "correo": (form.correo.data or "").strip()
    }


def verify_session(form):
    session.permanent = True
    session["payload"] = build_payload(form)
    session["verified"] = True


def flash_form_errors(form):
    for field, errors in form.errors.items():
        label = getattr(getattr(form, field), "label", field).text if hasattr(getattr(form, field), "label") else field
        for err in errors:
            flash(f"{label}: {err}", "danger")


@app.route("/", methods=["GET", "POST"]) # ruta principal con métodos GET y POST para el formulario 
def index():
    if request.method == "GET" and session.get("verified"):
        return redirect(url_for("exito"))

    form = SecureForm()
    if form.validate_on_submit():
        verify_session(form)
        logger.info("Usuario verificado: %s", session["payload"])
        flash("¡Verificación exitosa!", "success")
        next_url = session.pop("next", None)
        return redirect(next_url or url_for("exito"))

    elif form.is_submitted():
        flash_form_errors(form)
        logger.warning("Formulario inválido enviado: %s", form.errors)
        flash("Revisa el formulario.", "warning")
        return redirect(url_for("index", _anchor="form"))

    return render_template("index.html", form=form)

@app.route("/exito") # ruta de éxito tras verificación para mostrar datos en sesión
def exito():
    data = session.get("payload")  # payload es la info del usuario, que contiene nombre y correo, no lo hacemos pop para que se vea en el menú también, pop es para eliminarlo de la sesión
     # si no hay datos en sesión o no está verificada, redirigimos a index
    if not session.get("verified"):
        flash("No hay datos para mostrar. Completa el formulario primero.", "info")
        return redirect(url_for("index")) # redirigimos a index si no está verificada
     # si hay datos, renderizamos el template de éxito con los datos
    return render_template("exito.html", data=data)

# ----------------- Rutas protegidas -----------------
@app.route("/dashboard") # ruta protegida para el dashboard
@verified_required
def dashboard():
    return render_template("dashboard.html", data=session.get("payload")) # pasamos los datos de sesión al template con data=session.get("payload")

@app.route("/perfil") # ruta protegida para el perfil
@verified_required
def perfil():
    return render_template("perfil.html", data=session.get("payload")) # pasamos los datos de sesión al template con data=session.get("payload")

@app.route("/reportes") # ruta protegida para reportes
@verified_required
def reportes():
    return render_template("reportes.html", data=session.get("payload")) # pasamos los datos de sesión al template con data=session.get("payload")


@app.route("/healthz")
def healthz():
    logger.info("Health check requested")
    return {"status": "ok", "app": "recaptcha_v2"}, 200

# ----------------- Captchas personalizados -----------------
@app.route("/captcha_math", methods=["GET", "POST"])  # suma/resta simple
def captcha_math():
    form = SecureFormMath()
    # generamos los operandos y operación y los guardamos en session para validar
    if request.method == "GET":
        a = random.randint(1, 9)
        b = random.randint(1, 9)
        op = random.choice(["+", "-"])
        session["captcha_math"] = {"a": a, "b": b, "op": op}

    data = session.get("captcha_math") or {"a": 1, "b": 1, "op": "+"}

    if form.validate_on_submit():
        # calcular la respuesta correcta
        a = data.get("a")
        b = data.get("b")
        op = data.get("op")
        correct = a + b if op == "+" else a - b
        try:
            user = int((form.respuesta.data or "").strip())
        except ValueError:
            flash("Respuesta inválida. Ingresa un número.", "danger")
            return redirect(url_for("captcha_math"))

        if user == correct:
            verify_session(form)
            flash("Captcha matemático correcto.", "success")
            next_url = session.pop("next", None)
            return redirect(next_url or url_for("dashboard"))
        else:
            flash("Respuesta incorrecta. Intenta de nuevo.", "danger")
            return redirect(url_for("captcha_math"))

    return render_template("captcha_math.html", form=form, data=data)


@app.route("/captcha_scramble", methods=["GET", "POST"])  # texto revuelto
def captcha_scramble():
    form = SecureFormScramble()
    words = ["python", "flask", "captcha", "seguro", "usuario"]
    if request.method == "GET":
        word = random.choice(words)
        scrambled = "".join(random.sample(list(word), len(word)))
        session["captcha_scramble"] = {"word": word, "scrambled": scrambled}

    data = session.get("captcha_scramble") or {"word": "python", "scrambled": "python"}

    if form.validate_on_submit():
        user = (form.respuesta.data or "").strip().lower()
        if user == data.get("word"):
            verify_session(form)
            flash("Captcha de texto correcto.", "success")
            next_url = session.pop("next", None)
            return redirect(next_url or url_for("dashboard"))
        else:
            flash("Respuesta incorrecta. Revisa las letras y vuelve a intentar.", "danger")
            return redirect(url_for("captcha_scramble"))

    return render_template("captcha_scramble.html", form=form, data=data)


@app.route("/captcha_select", methods=["GET", "POST"])  # elegir la palabra correcta
def captcha_select():
    form = SecureFormSelect()
    options_pool = ["sol", "luna", "estrella", "planeta", "astro"]
    if request.method == "GET":
        correct = random.choice(options_pool)
        # generamos 3 distractores y mezclamos
        distractors = random.sample([w for w in options_pool if w != correct], 3)
        opts = distractors + [correct]
        random.shuffle(opts)
        session["captcha_select"] = {"correct": correct, "options": opts}

    data = session.get("captcha_select") or {"correct": "sol", "options": ["sol", "luna", "estrella", "planeta"]}

    if form.validate_on_submit():
        user = (form.respuesta.data or "").strip().lower()
        if user == data.get("correct"):
            verify_session(form)
            flash("Captcha de selección correcto.", "success")
            next_url = session.pop("next", None)
            return redirect(next_url or url_for("dashboard"))
        else:
            flash("Opción incorrecta. Intenta otra vez.", "danger")
            return redirect(url_for("captcha_select"))

    return render_template("captcha_select.html", form=form, data=data)

# ----------------------------------------------------
# recordemos que payload es la info del usuario, que contiene nombre y correo
# ----------------------------------------------------

@app.route("/salir", methods=["POST"]) # ruta para cerrar sesión, solo POST para mayor seguridad
def salir():
    session.clear()                   # limpiamos toda la sesión al cerrar sesión
    flash("Sesión cerrada. Verifícate de nuevo para acceder.", "info")
    return redirect(url_for("index")) # redirigimos a index tras cerrar sesión


if __name__ == "__main__": 
    app.run(debug=True, host="0.0.0.0", port=8095)
