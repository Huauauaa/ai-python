"""Unit tests for :mod:`lcel`."""

from __future__ import annotations

import pytest

from lcel import (
    Runnable,
    RunnableAssign,
    RunnableLambda,
    RunnableParallel,
    RunnablePassthrough,
    RunnableSequence,
)


class EchoRunnable(Runnable):
    """Concrete Runnable for tests."""

    def invoke(self, input: object) -> object:
        return input


def test_runnable_lambda_invoke() -> None:
    step = RunnableLambda(lambda x: x + 1)
    assert step.invoke(41) == 42


def test_runnable_passthrough_identity() -> None:
    passthrough = RunnablePassthrough()
    obj = object()
    assert passthrough.invoke(obj) is obj


def test_pipe_two_steps() -> None:
    double = RunnableLambda(lambda n: n * 2)
    inc = RunnableLambda(lambda n: n + 1)
    chain = double | inc
    assert chain.invoke(3) == 7


def test_pipe_three_steps_associative() -> None:
    """``((a | b) | c).invoke(x)`` equals manual nesting."""
    a = RunnableLambda(lambda x: x + 1)
    b = RunnableLambda(lambda x: x * 2)
    c = RunnableLambda(lambda x: -x)
    chain = a | b | c
    assert chain.invoke(5) == -12


def test_pipe_right_side_plain_callable() -> None:
    left = RunnableLambda(lambda s: s.strip())
    chain = left | str.upper
    assert chain.invoke("  hi  ") == "HI"


def test_runnable_sequence_or_not_implemented() -> None:
    seq = RunnableSequence(RunnableLambda(lambda x: x), RunnableLambda(lambda x: x))
    assert seq.__or__(object()) is NotImplemented


def test_echo_or_not_implemented() -> None:
    assert EchoRunnable().__or__(object()) is NotImplemented


def test_runnable_assign_extends_mapping() -> None:
    step = RunnablePassthrough.assign(length=lambda m: len(m["t"]))
    out = step.invoke({"t": "abc", "k": 1})
    assert out == {"t": "abc", "k": 1, "length": 3}


def test_runnable_assign_rejects_non_mapping() -> None:
    step = RunnableAssign({"x": lambda _: 1})
    with pytest.raises(TypeError, match="mapping"):
        step.invoke("not a dict")


def test_runnable_parallel_branches_same_input() -> None:
    step = RunnableParallel(
        d=RunnableLambda(lambda x: x * 2),
        t=lambda x: x * 3,
    )
    assert step.invoke(4) == {"d": 8, "t": 12}


def test_runnable_parallel_merge_pipeline() -> None:
    parallel = RunnableParallel(d=lambda x: x * 2, t=lambda x: x * 3)
    merge = RunnableLambda(lambda d: d["d"] + d["t"])
    chain = parallel | merge
    assert chain.invoke(5) == 25


def test_parallel_init_rejects_invalid_branch() -> None:
    with pytest.raises(TypeError, match="Expected"):
        RunnableParallel(bad=object())  # type: ignore[arg-type]
