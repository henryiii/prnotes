from __future__ import annotations

import importlib.metadata

import prnotes as m


def test_version() -> None:
    assert importlib.metadata.version("prnotes") == m.__version__
