"""Rutas de registro e inicio de sesión."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.database import SesionDB
from app.models import UsuarioDB
from app.schemas import Token, Usuario, UsuarioCrear
from app.seguridad import UsuarioActual, autenticar, crear_token, hashear_password

router = APIRouter(tags=["Usuarios"])


@router.post("/usuarios", response_model=Usuario, status_code=status.HTTP_201_CREATED)
def registrar_usuario(datos: UsuarioCrear, sesion: SesionDB):
    email = datos.email.lower()
    ya_existe = sesion.scalars(select(UsuarioDB).where(UsuarioDB.email == email)).first()
    if ya_existe:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un usuario con ese email",
        )

    usuario = UsuarioDB(email=email, password_hash=hashear_password(datos.password))
    sesion.add(usuario)
    sesion.commit()
    sesion.refresh(usuario)
    return usuario


@router.post("/auth/token", response_model=Token)
def iniciar_sesion(
    formulario: Annotated[OAuth2PasswordRequestForm, Depends()],
    sesion: SesionDB,
):
    """Inicia sesión y devuelve un token.

    Recibe un formulario (no JSON) con los campos `username` (tu email) y
    `password`, porque así lo define el estándar OAuth2 que usa /docs.
    """
    usuario = autenticar(sesion, formulario.username, formulario.password)
    if usuario is None:
        # Mismo mensaje si falla el email o la contraseña: no damos pistas.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=crear_token(usuario.id))


@router.get("/usuarios/me", response_model=Usuario)
def obtener_mi_usuario(usuario: UsuarioActual):
    return usuario
