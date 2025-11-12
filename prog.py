import attrs
from typing import Any, Generic, TypeVar, ParamSpec, Callable, Literal, Type
import util

PROG_CONFIG_PATH = "in/config/prog.json"
PROG_DIR = "in/prog"

log = util.logger_get("prog")


@attrs.define(kw_only=True)
class ProgConfig:
    enabled: list[str]


@attrs.define(kw_only=True)
class ProgRun:
    type: Literal["instant", "scheduled"]
    path: str | None = None
    interpreter: Literal["python"] | None = None

    def __attrs_post_init__(self):
        if self.type == "instant":
            assert self.path is not None, f"{self.path=}"
            assert self.interpreter is not None, f"{self.interpreter=}"
        elif self.type == "scheduled":
            assert self.path is None, f"{self.path=}"
            assert self.interpreter is None, f"{self.interpreter=}"


@attrs.define(kw_only=True)
class Prog:
    name: str
    run: ProgRun


# path_2_mtime = {}

def list_all_get():
    config = util.json_file_load_cached(PROG_CONFIG_PATH, ProgConfig)
    if isinstance(config, util.Error):
        return config
    name_2_prog: dict[str, Prog] = {}
    for prog_name in config.enabled:
        path = f"{PROG_DIR}/{prog_name}.json"
        prog = util.json_file_load_cached(path, Prog)
        if isinstance(prog, util.Error):
            log.error(f"prog:load_failed {path=} error={prog}")
            continue
        name_2_prog[prog_name] = prog
    return name_2_prog

def allowed_progs(user_name: str):
    name_2_prog = list_all_get()
    assert not isinstance(name_2_prog, util.Error)
    return list(name_2_prog.keys())

def list_get(user_name: str):
    name_2_prog = list_all_get()
    allowed = allowed_progs(user_name)
    if isinstance(name_2_prog, util.Error):
        return name_2_prog
    return {k: v for k, v in name_2_prog.items() if k in allowed}




def run(prog_name: str, user_name: str, args: dict[str, Any]):
    name_2_prog = list_all_get()
    allowed = allowed_progs(user_name)
    if prog_name not in allowed:
        return util.Error("user={} isn't allowed to run prog={}", (user_name, prog_name))


# x = list_get("")
# x = list_get("")
# x = list_get("")


# print(f"{x=}")
