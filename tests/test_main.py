"""Tests for ``main``."""

from __future__ import annotations

import pytest

import main


def test_main_prints_greeting(capsys: pytest.CaptureFixture[str]) -> None:
    main.main()
    assert capsys.readouterr().out.strip() == "Hello, world!"
