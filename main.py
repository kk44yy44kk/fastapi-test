import fastapi
from typing import Any, Annotated
import fastapi.security
import pydantic

###
import util
import auth

app = fastapi.FastAPI()

LOGIN_URL = "/api/auth/login"

oauth2_scheme = fastapi.security.OAuth2PasswordBearer(tokenUrl=LOGIN_URL)


class TokenPayload(pydantic.BaseModel):
    sub: str
    iat: int
    exp: int


def result_validate(result: Any | util.Error, user_error_code: int, other_error_message: str = "Error", other_error_code: int = fastapi.status.HTTP_400_BAD_REQUEST):
    "Throws when result is an error"
    print(f"{result=}")
    if isinstance(result, util.Error):
        if isinstance(result, util.ErrorForUser):
            raise fastapi.HTTPException(user_error_code, result.message_parse())
        raise fastapi.HTTPException(other_error_code, other_error_message)

def token_check(token: Annotated[str, fastapi.Depends(oauth2_scheme)]):
    ok = auth.token_validate(token)
    result_validate(ok, fastapi.status.HTTP_401_UNAUTHORIZED)
    return TokenPayload(sub="x", iat=-1, exp=-1)


Token = Annotated[TokenPayload, fastapi.Depends(token_check)]


@app.post(LOGIN_URL)
def endpoint_login(form: Annotated[fastapi.security.OAuth2PasswordRequestForm, fastapi.Depends()]):
    ok = auth.user_validate(form.username, form.password)
    result_validate(ok, fastapi.status.HTTP_401_UNAUTHORIZED)
    return {"access_token": auth.token_generate(form.username), "token_type": "bearer"}


@app.post("/api/hello")
def endpoint_hello(name: str, token: Token):
    return f"Hello {name}"
