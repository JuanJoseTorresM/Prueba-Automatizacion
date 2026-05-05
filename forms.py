from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, EmailField, SubmitField
from wtforms.validators import DataRequired, Length, Email


class UserInfoMixin:
    nombre = StringField(
        "Usuario",
        validators=[DataRequired("El usuario es obligatorio."), Length(min=3, max=50)],
        render_kw={"placeholder": "Tu usuario"}
    )

    correo = EmailField(
        "Correo",
        validators=[DataRequired("El correo es obligatorio."), Email("Correo inválido.")],
        render_kw={"placeholder": "tucorreo@usta.com"}
    )


class SecureForm(FlaskForm):
    """Formulario principal con reCAPTCHA para verificar humanos."""
    nombre = UserInfoMixin.nombre
    correo = UserInfoMixin.correo
    recaptcha = RecaptchaField()
    submit = SubmitField("Enviar")


class CaptchaForm(FlaskForm):
    """Formulario genérico para los captchas personalizados."""
    respuesta = StringField(
        "Respuesta",
        validators=[DataRequired("Responde el captcha para continuar.")],
        render_kw={"placeholder": "Tu respuesta"}
    )
    submit = SubmitField("Validar")


class SecureCaptchaForm(UserInfoMixin, CaptchaForm):
    """Formulario de captcha que incluye nombre, correo y respuesta."""
    submit = SubmitField("Enviar")


class SecureFormMath(SecureCaptchaForm):
    """Formulario para captcha matemático."""


class SecureFormScramble(SecureCaptchaForm):
    """Formulario para captcha scramble."""


class SecureFormSelect(SecureCaptchaForm):
    """Formulario para captcha de selección."""
