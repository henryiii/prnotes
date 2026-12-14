from typing import Protocol


class PullRequest(Protocol):
    @property
    def merged_at(self) -> object: ...


class Label(Protocol):
    @property
    def name(self) -> str: ...


class Issue(Protocol):
    @property
    def pull_request(self) -> PullRequest: ...

    @property
    def labels(self) -> list[Label]: ...

    @property
    def body(self) -> str: ...

    @property
    def html_url(self) -> str: ...

    @property
    def title(self) -> str: ...

    @property
    def number(self) -> int: ...
