from fastapi import (
    FastAPI,
    HTTPException,
    Request,
    UploadFile,
    File
)

from fastapi.responses import JSONResponse

from pydantic import BaseModel, Field, field_validator

from typing import Optional

from jose import jwt, JWTError

from passlib.context import CryptContext

from datetime import (
    datetime,
    timedelta,
    timezone
)

import time

from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm

from fastapi import Depends

from fastapi import BackgroundTasks

# =========================================================
# FASTAPI APP CONFIG
# =========================================================

app = FastAPI(
    title="FastAPI JWT Learning",
    description="Learning FastAPI with JWT Authentication",
    version="1.0.0"
)


# =========================================================
# JWT CONFIG
# =========================================================

SECRET_KEY = "mysecretkey"

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 30


# =========================================================
# PASSWORD HASHING
# =========================================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


# =========================================================
# FAKE DATABASE
# =========================================================

fake_users_db = {}


# =========================================================
# PYDANTIC MODELS
# =========================================================

class Address(BaseModel):
    city: str
    pincode: str


class UserCreate(BaseModel):
    username: str
    password: str
    phone: Optional[str] = None
    address: Address

class UserResponse(BaseModel):
    username: str

class Message(BaseModel):
    message: str


class TextRequest(BaseModel):
    text: str = Field(
        min_length=3,
        max_length=100,
        example="hello world"
    )


class UserRegister(BaseModel):

    username: str = Field(
        min_length=3,
        max_length=20,
        example="dev"
    )

    password: str = Field(
        min_length=8,
        max_length=64,
        example="hello123"
    )

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):    
        if password := value.strip():

            if len(password) < 8:

                raise ValueError(
                    "Password too short"
                )

            return password


class UserLogin(BaseModel):

    username: str = Field(
        min_length=3,
        max_length=20,
        example="dev"
    )

    password: str = Field(
        min_length=8,
        max_length=64,
        example="hello123"
    )

# =========================================================
# PASSWORD FUNCTIONS
# =========================================================

def hash_password(password: str):

    return pwd_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
):

    return pwd_context.verify(
        plain_password,
        hashed_password
    )


# =========================================================
# JWT FUNCTIONS
# =========================================================

def create_access_token(data: dict):

    to_encode = data.copy()

    expire = datetime.now(
        timezone.utc
    ) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({
        "exp": expire
    })

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt


def verify_token(token: str):

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:

            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return username

    except JWTError:

        raise HTTPException(
            status_code=401,
            detail="Token verification failed"
        )


# =========================================================
# CUSTOM EXCEPTION
# =========================================================

class InvalidFileException(Exception):

    def __init__(self, message: str):

        self.message = message


# =========================================================
# EXCEPTION HANDLERS
# =========================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException
):

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "message": exc.detail
        }
    )


@app.exception_handler(InvalidFileException)
async def invalid_file_exception_handler(
    request: Request,
    exc: InvalidFileException
):

    return JSONResponse(
        status_code=400,
        content={
            "error": exc.message,
            "type": "InvalidFileException"
        }
    )


# =========================================================
# MIDDLEWARE
# =========================================================

@app.middleware("http")
async def log_requests(
    request: Request,
    call_next
):

    start_time = time.time()

    response = await call_next(request)

    process_time = time.time() - start_time

    print(
        f"{request.method} "
        f"{request.url} "
        f"completed in "
        f"{process_time:.4f}s"
    )

    return response


# =========================================================
# BASIC ROUTES
# =========================================================

@app.get(
    "/",
    tags=["Home"],
    response_model=Message,
    summary="Home API"
)
def home():

    return Message(
        message="Hello World"
    )

@app.get(
    "/info",
    tags=["Info"],
    response_model=UserResponse,
    summary="Info API"
)
def info():
    return UserCreate(
        username="dev", 
        password="hello123",
        phone=None,
        address=Address(
            city="Bangalore",
            pincode="560001"
        ))


@app.get(
    "/health",
    tags=["Health"],
    response_model=Message,
    summary="Health Check API"
)
def health():

    return Message(
        message="Health check passed"
    )


@app.get(
    "/square/{n}",
    tags=["Math"],
    response_model=Message,
    summary="Square API"
)
def square_count(n: int):

    return Message(
        message=f"Square of {n} is {n**2}"
    )


@app.get(
    "/search",
    tags=["Search"],
    response_model=Message,
    summary="Search API"
)
def search(query: str):

    return Message(
        message=f"Search results for query: {query}"
    )


# =========================================================
# TEXT ROUTE
# =========================================================

@app.post(
    "/text",
    tags=["Text"],
    response_model=Message,
    summary="Create Text API"
)
def create_text(payload: TextRequest):

    return Message(
        message=f"Text created: {payload.text}"
    )


# =========================================================
# FILE UPLOAD
# =========================================================

@app.post(
    "/upload",
    tags=["Files"],
    summary="Upload File API"
)
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):

    if not file.content_type.startswith(
        "image/"
    ):

        raise InvalidFileException(
            "Only image files are allowed"
        )
    background_tasks.add_task(
        process_file,
        filename=file.filename
    )
    return JSONResponse(
        status_code=200,
        content={
            "message": "File uploaded successfully",
            "filename": file.filename
        }
    )

def process_file(filename: str):

    print(f"Processing started: {filename}")

    time.sleep(10)

    print(f"Processing completed: {filename}")


# =========================================================
# REGISTER
# =========================================================

@app.post(
    "/register",
    tags=["Authentication"],
    summary="Register User"
)
def register(user: UserRegister):

    if user.username in fake_users_db:

        raise HTTPException(
            status_code=400,
            detail="User already exists"
        )

    hashed_password = hash_password(
        user.password
    )

    fake_users_db[user.username] = {

        "username": user.username,

        "hashed_password": hashed_password
    }

    return {
        "message": "User registered successfully"
    }


# =========================================================
# LOGIN
# =========================================================

@app.post(
    "/login",
    tags=["Authentication"],
    summary="Login User"
)
def login(form_data: OAuth2PasswordRequestForm = Depends()):

    db_user = fake_users_db.get(
        form_data.username
    )

    if not db_user:

        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    if not verify_password(
        form_data.password,
        db_user["hashed_password"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    access_token = create_access_token(
        data={
            "sub": form_data.username
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# =========================================================
# PROTECTED ROUTE
# =========================================================

@app.get(
    "/profile",
    tags=["Authentication"],
    summary="Protected Profile API"
)
def profile(token: str):

    username = verify_token(token)

    return {
        "message": f"Welcome {username}"
    }

# =========================================================
# OAUTH2 PASSWORD BEARER
# =========================================================

@app.get(
    "/oauth2-profile",
    tags=["Authentication"],
    summary="OAuth2 Protected Profile API"
)
def oauth2_profile(
    token: str = Depends(
        OAuth2PasswordBearer(
            tokenUrl="/login"
        )
    )
):

    username = verify_token(token)

    return {
        "message": f"Welcome {username}"
    }