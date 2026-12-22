"""Contraseñas, tokens JWT y la dependencia que identifica al usuario.

Flujo:
1. El usuario se registra: guardamos el hash de su contraseña.
2. Inicia sesión con email y contraseña: si son correctos, le damos un token.
3. En cada petición envía el token en la cabecera  Authorization: Bearer <token>.
4. `obtener_usuario_actual` lee el token y devuelve el usuario.
"""

from datetime import timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import ALGORITMO_JWT, MINUTOS_VALIDEZ_TOKEN, SECRET_KEY
from app.database import SesionDB, ahora_utc
from app.models import UsuarioDB

# Argon2: algoritmo recomendado para guardar contraseñas. Es lento a propósito,
# para que probar millones de contraseñas sea muy costoso.
_hasher = PasswordHash.recommended()

# Le dice a FastAPI (y al botón "Authorize" de /docs) dónde se pide el token.
_esquema_oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/token")


def hashear_password(password: str) -> str:
    return _hasher.hash(password)


def verificar_password(password: str, password_hash: str) -> bool:
    return _hasher.verify(password, password_hash)


# Hash de una contraseña cualquiera, para gastar el mismo tiempo cuando el email
# no existe. Así no se puede averiguar qué emails están registrados midiendo
# cuánto tarda la respuesta.
_HASH_FALSO = hashear_password("contraseña-que-no-usa-nadie")


def autenticar(sesion: Session, email: str, password: str) -> UsuarioDB | None:
    """Devuelve el usuario si el email y la contraseña son correctos."""
    usuario = sesion.scalars(select(UsuarioDB).where(UsuarioDB.email == email.lower())).first()
    if usuario is None:
        verificar_password(password, _HASH_FALSO)
        return None
    if not verificar_password(password, usuario.password_hash):
        return None
    return usuario


def crear_token(usuario_id: int, minutos_validez: int = MINUTOS_VALIDEZ_TOKEN) -> str:
    """Crea un token firmado que dice "soy el usuario X" y caduca en N minutos."""
    datos = {
        "sub": str(usuario_id),  # "subject": a quién pertenece el token
        "exp": ahora_utc() + timedelta(minutes=minutos_validez),  # caducidad
    }
    return jwt.encode(datos, SECRET_KEY, algorithm=ALGORITMO_JWT)


def obtener_usuario_actual(
    token: Annotated[str, Depends(_esquema_oauth2)],
    sesion: SesionDB,
) -> UsuarioDB:
    """Dependencia: devuelve el usuario del token o responde 401."""
    no_autorizado = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido o caducado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # decode comprueba la firma y la caducidad; si algo falla, lanza un error.
        datos = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITMO_JWT])
        usuario_id = int(datos["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise no_autorizado from None

    usuario = sesion.get(UsuarioDB, usuario_id)
    if usuario is None:
        raise no_autorizado
    return usuario


# Atajo para las rutas: un parámetro de este tipo exige haber iniciado sesión.
UsuarioActual = Annotated[UsuarioDB, Depends(obtener_usuario_actual)]
