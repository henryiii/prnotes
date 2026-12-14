from collections.abc import AsyncIterable, Iterable

import ghapi.all

from prnotes.types import Issue


class Api:
    def __init__(self, owner: str, repo: str, token: str) -> None:
        self.api = ghapi.all.GhApi(owner=owner, repo=repo, token=token, sync=False)

    def get_by_label(self, label: str) -> AsyncIterable[Issue]:
        issues_pages: AsyncIterable[Iterable[Issue]] = ghapi.page.paged(
            self.api.issues.list_for_repo, labels=label, state="closed", per_page=100
        )
        # The server can be out of sync on merged PRs, so checking again here.
        # We only want merged pull requests, not just closed ones.
        return (
            issue
            async for page in issues_pages
            for issue in page
            if any(lab.name == label for lab in issue.labels)
            and issue.pull_request.merged_at
        )
