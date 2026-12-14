import re
import subprocess
from collections.abc import AsyncIterable

from rich import print
from rich.syntax import Syntax

from prnotes.types import Issue


def auto_token() -> str:
    result = subprocess.run(
        ["gh", "auth", "token"], capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        return ""
    return result.stdout.strip()


async def process_prs(
    prs: AsyncIterable[Issue],
    regex: re.Pattern[str],
    cats_title: re.Pattern[str],
    cats_descr: dict[str, str],
) -> None:
    missing = []
    old = []
    cats: dict[str, dict[str, list[str]]] = {c: {} for c in cats_descr}

    async for pr in prs:
        if "```rst" in pr.body:
            old.append(pr)
            continue

        changelog = regex.search(pr.body or "")
        if not changelog:
            missing.append(pr)
            continue

        msg = changelog.group("content").strip()
        if not msg:
            missing.append(pr)
            continue
        msg = msg.removeprefix("* ")
        if not msg.startswith("- "):
            msg = "- " + msg
        if not msg.endswith("."):
            msg += "."
        if msg == "- Placeholder.":
            missing.append(pr)
            continue

        msg += f"\n  [#{pr.number}]({pr.html_url})"
        title = cats_title.match(pr.title)
        cat = title.group("cat").lower() if title else "unknown"
        sub = (title.group("sub") or "").lower() if title else ""
        if cat not in cats:
            cat, sub = "unknown", ""
        cats[cat].setdefault(sub, []).append(msg)

    for cat, subs in cats.items():
        if subs:
            print(f"[bold]{cats_descr[cat]}:")
            print()
            # An empty subcategory sorts first, so plain entries lead the section
            for sub in sorted(subs):
                if sub:
                    print(f"<!-- {cat}({sub}) -->")
                    print()
                for msg in subs[sub]:
                    print(Syntax(msg, "md", theme="ansi_light", word_wrap=True))
                    print()
                print()

    if missing:
        print()
        print("[blue]" + "-" * 30)
        print()

        for pr in missing:
            print(f"[red bold]Missing:[/red bold][red] {pr.title}")
            print(f"[red]  {pr.html_url}\n")

        print("[bold]Template:\n")
        msg = "## Suggested changelog entry:"
        print(Syntax(msg, "md", theme="ansi_light"))

    if old:
        print()
        print("[red]" + "-" * 30)
        print()

        for issue in old:
            print(f"[red bold]Old:[/red bold][red] {issue.title}")
            print(f"[red]  {issue.html_url}\n")

    print()
