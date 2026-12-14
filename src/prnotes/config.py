import argparse
import tomllib
from pathlib import Path
from typing import Any, Literal

import msgspec


class Input(msgspec.Struct, forbid_unknown_fields=True, kw_only=True, rename="kebab"):
    regex: str


class Cats(msgspec.Struct, forbid_unknown_fields=True, kw_only=True, rename="kebab"):
    mode: Literal["conventional"]
    title: str = r"(?P<cat>\w+)(?:\((?P<sub>[^)]+)\))?!?:"
    entries: dict[str, str]


class Selection(
    msgspec.Struct, forbid_unknown_fields=True, kw_only=True, rename="kebab"
):
    mode: Literal["labels"]
    label: str


class Config(msgspec.Struct, forbid_unknown_fields=True, kw_only=True, rename="kebab"):
    repo: str
    token_env: str = ""  # environment variable to get the token from, if set
    input: Input
    selection: Selection
    cats: Cats


def load_config(path: Path, args: argparse.Namespace) -> Config:
    with path.open("rb") as f:
        contents = tomllib.load(f)["tool"]["prnotes"]
    raw = _merge_overrides(contents, args)
    return msgspec.convert(raw, Config)


def get_schema() -> dict[str, Any]:
    schema = msgspec.json.schema(Config)
    schema["$schema"] = "http://json-schema.org/draft-07/schema#"
    return schema


def add_overrides(
    parser: argparse.ArgumentParser,
    struct: type[msgspec.Struct],
    prefix: tuple[str, ...] = (),
) -> None:
    for f in msgspec.inspect.type_info(struct).fields:  # type: ignore[attr-defined]
        path = (*prefix, f.encode_name)  # kebab names from rename="kebab"
        t = f.type.type if isinstance(f.type, msgspec.inspect.Metadata) else f.type
        if isinstance(t, msgspec.inspect.StructType):
            add_overrides(parser, t.cls, path)  # nested table: recurse
            continue
        kw: dict[str, Any] = {
            "dest": "cfg." + ".".join(path),
            "default": argparse.SUPPRESS,
        }
        match t:
            case msgspec.inspect.BoolType():
                kw["action"] = argparse.BooleanOptionalAction
            case msgspec.inspect.LiteralType():
                kw["choices"] = t.values
            case msgspec.inspect.ListType():
                kw["action"] = "append"
            case msgspec.inspect.DictType():
                kw |= {"action": "append", "type": lambda s: tuple(s.split("=", 1))}
        parser.add_argument("--" + "-".join(path), **kw)


def _merge_overrides(raw: dict[str, Any], ns: argparse.Namespace) -> dict[str, Any]:
    """Write each CLI value into the nested TOML dict at its dotted path."""
    for dest, value in vars(ns).items():
        if not dest.startswith("cfg."):
            continue  # not a config flag, such as --dry-run
        *parents, leaf = dest.removeprefix("cfg.").split(".")
        node = raw
        for p in parents:
            node = node.setdefault(p, {})
        if isinstance(node.get(leaf), dict):
            node[leaf] = {**node[leaf], **dict(value)}  # dict flags add keys
        else:
            node[leaf] = (
                dict(value)
                if isinstance(value, list) and value and isinstance(value[0], tuple)
                else value
            )
    return raw
