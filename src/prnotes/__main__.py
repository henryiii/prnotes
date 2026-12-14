import argparse
import asyncio
import os
import re
import typing
from pathlib import Path

import prnotes.config
import prnotes.processor
import prnotes.remote


class CollectError(Exception):
    pass


async def collect(args: argparse.Namespace) -> None:
    config = prnotes.config.load_config(Path("pyproject.toml"), args)
    token = (
        os.environ.get(config.token_env)
        if config.token_env
        else prnotes.processor.auto_token()
    )
    if not token:
        msg = "GitHub token is required. Set via envvar or GitHub CLI."
        raise CollectError(msg)
    owner, slash, repo = config.repo.partition("/")
    if not slash:
        msg = "Repository must be in the format 'owner/repo'."
        raise CollectError(msg)
    api = prnotes.remote.Api(owner, repo, token)
    match config.selection.mode:
        case "labels":
            prs = api.get_by_label(config.selection.label)
        case mode:
            typing.assert_never(mode)
    pattern = re.compile(config.input.regex, re.DOTALL | re.MULTILINE | re.VERBOSE)
    title = re.compile(config.cats.title, re.MULTILINE | re.VERBOSE)
    await prnotes.processor.process_prs(prs, pattern, title, config.cats.entries)


async def show_config(args: argparse.Namespace) -> None:
    config = prnotes.config.load_config(Path("pyproject.toml"), args)
    print(config)  # noqa: T201


def main() -> None:
    parser = argparse.ArgumentParser(description="Process PR notes configuration.")
    prnotes.config.add_overrides(parser, prnotes.config.Config)

    subcommand = parser.add_subparsers()

    show_config_cmd = subcommand.add_parser(
        "show-config", help="Show the PR notes configuration."
    )
    show_config_cmd.set_defaults(func=show_config)

    collect_cmd = subcommand.add_parser("collect", help="Collect the PR notes.")
    collect_cmd.set_defaults(func=collect)

    args = parser.parse_args()
    if hasattr(args, "func"):
        try:
            asyncio.run(args.func(args))
        except CollectError as e:
            parser.error(str(e))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
