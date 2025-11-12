import pydantic

###
import util


class User(pydantic.BaseModel):
    name: str
    password: str


fake_db_users: dict[str, User] = {"admin": User(name="admin", password="123")}


def user_validate(user_name: str, user_password: str):
    user = fake_db_users.get(user_name)
    if user is None:
        return util.ErrorForUser("Invalid username")
    if user.password != user_password:
        return util.ErrorForUser("Invalid password")


def token_validate(token: str):
    if token != "ok":
        return util.ErrorForUser("Invalid token")


def token_generate(user_name: str):
    return "ok"
