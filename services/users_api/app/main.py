from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db import Base, engine, get_db
from app import models, schemas, security
from app.messaging import publish_audit_event


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Users API (microservice)")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def get_current_user(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> models.User:
    payload = security.verify_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )

    username: str | None = payload.get("sub")
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido (sem 'sub')",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = get_user_by_username(db, username=username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário do token não encontrado",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/register", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def register(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    hashed_pass = security.hash_password(user_data.password)
    new_user = models.User(
        username=user_data.username,
        email=user_data.email,
        nome=user_data.nome,
        cpf=user_data.cpf,
        hashed_password=hashed_pass,
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Usuário já existe."
        )

    publish_audit_event(
        {
            "event_type": "user.registered",
            "actor_user_id": new_user.id,
            "target_user_id": new_user.id,
            "details": {"username": new_user.username},
        }
    )
    return new_user


@app.post("/login", response_model=schemas.Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = get_user_by_username(db, form_data.username)
    if not user or not security.verify_password(
        form_data.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha incorretos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = security.create_access_token(data={"sub": user.username})
    publish_audit_event(
        {
            "event_type": "user.login",
            "actor_user_id": user.id,
            "target_user_id": user.id,
            "details": {},
        }
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/me", response_model=schemas.User)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user


@app.get("/profile/{user_id}", response_model=schemas.User)
def get_user_profile(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if current_user.id != user_id:
        publish_audit_event(
            {
                "event_type": "access.denied",
                "actor_user_id": current_user.id,
                "target_user_id": user_id,
                "details": {"route": "/profile/{user_id}"},
            }
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para acessar este perfil!",
        )

    user_profile = db.query(models.User).filter(models.User.id == user_id).first()
    if user_profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado"
        )

    publish_audit_event(
        {
            "event_type": "profile.viewed",
            "actor_user_id": current_user.id,
            "target_user_id": user_id,
            "details": {},
        }
    )
    return user_profile


@app.get("/")
def root():
    return {"message": "Users API is running"}
