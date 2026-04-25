"""Smoke tests for ``demo`` helpers."""

from __future__ import annotations

import pytest

import demo


def test_demo_linear_pipe_prints(capsys: pytest.CaptureFixture[str]) -> None:
    demo.demo_linear_pipe()
    out = capsys.readouterr().out
    assert "HELLO LCEL" in out


def test_demo_dict_pipeline_result(capsys: pytest.CaptureFixture[str]) -> None:
    demo.demo_dict_between_steps()
    assert "n=70" in capsys.readouterr().out


def test_run_lcel_demos_runs_without_error(capsys: pytest.CaptureFixture[str]) -> None:
    demo.run_lcel_demos()
    captured = capsys.readouterr().out
    assert "自建 LCEL" in captured
    assert "并行分支:" in captured
