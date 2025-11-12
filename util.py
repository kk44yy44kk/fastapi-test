import attrs
from typing import Any, Generic, TypeVar, ParamSpec, Callable, Literal, Type
import traceback
import os
import cattrs
import json
import logging


@attrs.define
class Error:
    message: str
    values: tuple[Any, ...] = tuple()

    def __attrs_post_init__(self):
        assert len(self.values) == self.message.count("{}"), f"Different ammount of {self.values=} and '{{}}'s in {self.message=}"

    def message_parse(self) -> str:
        return self.message.format(*map(repr, self.values))

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(\"{self.message_parse()}\")"

    def __bool__(self):
        raise Exception(f"Error cant be converted to a bool, error={self}")

    def __eq__(self, value: object) -> bool:
        raise Exception(f"Error cant be compared (use the 'isinstance' function or the 'is' keyword), error={self}")


class ErrorForUser(Error):
    pass


T = TypeVar("T")
E = TypeVar("E", bound=BaseException)


@attrs.define
class ErrorFromException(Error, Generic[E]):
    e: E = attrs.field(kw_only=True)

    def __str__(self) -> str:
        err_str = super().__str__()
        exc_str = repr(self.e)
        exc_trace_str = "".join(traceback.format_exception(self.e))
        return f"{err_str} from {exc_str}, traceback=(\n{exc_trace_str})"

    def __bool__(self):
        raise Exception(f"Error cant be converted to a bool, error={self}")

    def __eq__(self, value: object) -> bool:
        raise Exception(f"Error cant be compared (use the 'isinstance' function or the 'is' keyword), error={self}")


# P = ParamSpec("P")
# T = TypeVar("T")


# def pcall(fun: Callable[P, T], error_message: str, error_values: tuple[Any, ...] = (), *args: P.args, **kwargs: P.kwargs) -> T | ErrorFromException[Exception]:
#     try:
#         return fun(*args, **kwargs)
#     except Exception as e:
#         return ErrorFromException(error_message, error_values, e=e)


# def file_changed(path: str, path_2_mtime: dict[str, float]) -> tuple[bool, float | Error]:
#     "Returns an Error when the file doesn't exist"
#     if not os.path.isfile(path):
#         return True, Error("File {} doesn't exist", (path,))
#     mtime_last = path_2_mtime.get(path)
#     mtime = os.path.getmtime(path)
#     return mtime != mtime_last, mtime


def obj_2_json(obj: Any) -> str | ErrorFromException[Exception]:
    try:
        return json.dumps(cattrs.unstructure(obj))
    except Exception as e:
        return ErrorFromException("obj_2_json:fail obj={}", (obj,), e=e)


def json_2_obj(data: str | bytes | bytearray, cls: Type[T]) -> T | ErrorFromException[Exception]:
    try:
        dict = json.loads(data)
        return cattrs.structure(dict, cls)
    except Exception as e:
        return ErrorFromException("json_2_obj:fail data={}", (data,), e=e)


def json_file_load(path: str, cls: Type[T]) -> T | Error:
    try:
        with open(path, "r", encoding="utf-8") as f:
            obj = json_2_obj(f.read(), cls)
            return obj
    except Exception as e:
        return ErrorFromException("json_file_load:file_read_fail path={}", (path,), e=e)


# def json_file_load_if_changed(path: str, cls: Type[T], *, mut_path_2_mtime: dict[str, float]):
#     "Returns (changedl, data|read fai)"
#     changed, mtime = file_changed(path, mut_path_2_mtime)
#     if isinstance(mtime, Error):
#         return True, mtime
#     if not changed:
#         return False, None
#     mut_path_2_mtime[path] = mtime
#     obj = json_file_load(path, cls)
#     return True, obj


def logger_get(name: str):
    logger=logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    console_handler = logging.StreamHandler()
    formatter = logging.Formatter('%(levelname)s: %(message)s')
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    return logger


def _json_file_load_cached(path: str, cls: Type[T], *, mut_cache: dict[str, tuple[float, Any]]):
    if not os.path.exists(path):
        return Error("File {} doesn't exist", (path,))
    last = mut_cache.get(path)
    mtime = os.path.getmtime(path)
    if last is not None:
        last_mtime, last_obj = last
        if mtime == last_mtime:
            print("F I LE NOT CHANGED")
            assert isinstance(last_obj, Error) or isinstance(last_obj, cls), f"{last_obj=} should be of type {cls=}"
            return last_obj
    print("reading file...")
    obj = json_file_load(path, cls)
    mut_cache[path] = (mtime, obj)
    return obj


_file_load_cached_cache = {}

def json_file_load_cached(path: str, cls: Type[T]):
    return _json_file_load_cached(path, cls, mut_cache=_file_load_cached_cache)

if __name__ == "__main__":
    json_file_load_cached("in/prog/bad.json", int)
    json_file_load_cached("in/prog/bad.json", int)
# @attrs.define(kw_only=True)
    json_file_load_cached("in/prog/bad.json", int)
# @attrs.define(kw_only=True)
# class X:
#     a: str
#     b: str


# # path_2_mtime = {}
# # changed, obj = json_file_load_if_changed("json.json", X, mut_path_2_mtime=path_2_mtime)
# # print(f"{changed=}, {obj=}")
# # changed, obj = json_file_load_if_changed("json.json", X, mut_path_2_mtime=path_2_mtime)
# # print(f"{changed=}, {obj=}")


# e = ErrorFromException("E",e=Exception())
# print(e == "e")
