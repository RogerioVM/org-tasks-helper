from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response, UploadFile, File
from sqlalchemy.orm import Session

import warnings
import io
import uuid
from pathlib import Path ## Trabalha com caminhos de arquivos sem depender do SO
from PIL import Image, UnidentifiedImageError ## Trabalha com imagens: qualidade, load, etc.

from fastapi.staticfiles import StaticFiles

from database import Base, engine, get_db
from models import User
from schemas import (
    SessionCreate,
    SessionResponse,
    UserCreate,
    UserUpdate,
    UserResponse,
    TaskCreate,
    TaskUpdate,
    TaskResponse,
)

from services.tasks import (
    create_task,
    delete_task as delete_task_service,
    get_task_by_id,
    list_tasks,
    update_task as update_task_service,
    patch_task as patch_task_service,
)

from services.users import (
    create_user as create_user_service,
    get_user_by_id,
    list_users,
    update_user_service,
    patch_user_service,
    delete_user_service
)

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "uploads" / "profile-pictures"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_FORMATS = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp",
}

app.mount(
    "/media",
    StaticFiles(directory="uploads"),
    name="media",
) ## Monta uma rota para exibir arquivos estáticos no frontend (fotos)

# Base.metadata.create_all(bind=engine) 
#         ↑
# ## Ao usar Alembic, ele passa a gerenciar as alterações do banco, não necessitando cria-lo ao iniciar o app

###################### Handles User ######################

def get_current_user(
    x_user_id: str = Header(...),
    db: Session = Depends(get_db),
) -> User:

    user = get_user_by_id(db, x_user_id)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid user",
        )

    return user

@app.post("/users")
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
):
    new_user = create_user_service(db, user)

    return {
        "id": new_user.id
    }

@app.get("/users/me", response_model=UserResponse) ## Aqui, o Django pode consultar perfil sem precisar ir no DB
def get_current_user_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user

@app.post(
    "/users/me/profile-picture",
    response_model=UserResponse,
)
async def upload_profile_picture(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Ler o arquivo
    contents = await file.read(MAX_FILE_SIZE + 1)

    if len(contents) > MAX_FILE_SIZE:
        await file.close()
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 5 MB limit",
        )

    try:
        # 2. Validar e decodificar a imagem
        with warnings.catch_warnings():
            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning,
            )

            image = Image.open(io.BytesIO(contents))
            image.verify()

            image = Image.open(io.BytesIO(contents))

            if image.format not in ALLOWED_FORMATS:
                raise HTTPException(
                    status_code=415,
                    detail="Only JPEG, PNG and WebP images are allowed",
                )

            width, height = image.size

            if (
                width > 5000
                or height > 5000
                or width * height > 20_000_000
            ):
                raise HTTPException(
                    status_code=413,
                    detail="Image dimensions exceed the allowed limit",
                )

            image.load()

        # 3. Normalizar a imagem
        image_format = image.format

        if image_format == "JPEG":
            image = image.convert("RGB")

        elif image_format == "PNG":
            image = image.convert("RGBA")

        elif image_format == "WEBP":
            image = image.convert(
                "RGBA" if "A" in image.getbands() else "RGB"
            )

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ):
        await file.close()
        raise HTTPException(
            status_code=400,
            detail="Invalid image file",
        )

    finally:
        await file.close()

    # 4. Gerar um nome único
    extension = ALLOWED_FORMATS[image_format]
    filename = f"{uuid.uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / filename

    # 5. Salvar a imagem
    image.save(file_path, format=image_format)

    # 6. Atualizar o caminho no banco
    old_picture = current_user.profile_picture

    current_user.profile_picture = f"profile-pictures/{filename}"

    try:
        db.commit()
        db.refresh(current_user)

    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise

    # 7. Excluir a imagem anterior
    if old_picture:
        old_path = UPLOAD_DIR / Path(old_picture).name

        if old_path.parent == UPLOAD_DIR:
            old_path.unlink(missing_ok=True)

    return current_user


@app.get("/users", response_model=list[UserResponse])
def get_users(
    db: Session = Depends(get_db),
):
    return list_users(db)


@app.put("/user/{user_id}", response_model=UserResponse)
def update_user_endpoint(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = get_user_by_id(
        db=db,
        user_id=current_user.id,
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return update_user_service(
        db=db,
        user=user,
        user_data=user_data,
    )


@app.patch("/user/{user_id}", response_model=UserResponse)
def patch_user_endpoint(
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    changes = user_data.model_dump(
        exclude_unset=True,
    )

    if not changes:
        raise HTTPException(
            status_code=422,
            detail="At least one field must be provided",
        )

    if any(value is None for value in changes.values()):
        raise HTTPException(
            status_code=422,
            detail="Fields cannot be null",
        )

    user = get_user_by_id(
        db=db,
        user_id=current_user.id,
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return patch_user_service(
        db=db,
        user=user,
        user_data=user_data,
    )

@app.delete("/users/{user_id}", status_code=204)
def delete_user( user_id: str, db: Session = Depends(get_db)):
    deleted = delete_user_service(
        db=db,
        user_id=user_id,
    )
       
    
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )


###################### Handles Session ######################

@app.post("/sessions", response_model=SessionResponse)
def create_session(
    session_data: SessionCreate,
    db: Session = Depends(get_db),
):

    user = get_user_by_id(
        db,
        session_data.id,
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail=(
                "No user with this ID, "
                "please try again or make an account"
            ),
        )

    return user


###################### Handles Tasks ######################

@app.post("/tasks", response_model=TaskResponse)
def create_task_endpoint(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_task(
        db=db,
        task_data=task_data,
        user_id=current_user.id,
    )

@app.get("/tasks", response_model=list[TaskResponse])

def get_tasks(
    response: Response,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    tasks, total = list_tasks(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
    )

    response.headers["X-Total-Count"] = str(total)

    return tasks


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    task = get_task_by_id(
        db=db,
        task_id=task_id,
        user_id=current_user.id,
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return task

@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task_endpoint(
    task_id: int,
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = get_task_by_id(
        db=db,
        task_id=task_id,
        user_id=current_user.id,
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return update_task_service(
        db=db,
        task=task,
        task_data=task_data,
    )
    
@app.patch(
    "/tasks/{task_id}",
    response_model=TaskResponse,
)
def patch_task_endpoint(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    changes = task_data.model_dump(
        exclude_unset=True,
    )

    if not changes:
        raise HTTPException(
            status_code=422,
            detail="At least one field must be provided",
        )

    if any(value is None for value in changes.values()):
        raise HTTPException(
            status_code=422,
            detail="Fields cannot be null",
        )

    task = get_task_by_id(
        db=db,
        task_id=task_id,
        user_id=current_user.id,
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return patch_task_service(
        db=db,
        task=task,
        task_data=task_data,
    )

@app.delete(
    "/tasks/{task_id}",
    status_code=204,
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    task = get_task_by_id(
        db=db,
        task_id=task_id,
        user_id=current_user.id,
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    delete_task_service(
        db=db,
        task=task,
    )