"""Unit tests for the leakage-aware splits (V1).

These use tiny *synthetic* Case objects with known structure, so the expected
answers are obvious and the tests run without the RCAEval dataset on disk.

Synthetic world: 3 apps (ob/ss/tt) x 2 services x 3 fault types x 2 reps = 36 cases.
"""

from pathlib import Path

import pytest

from eval.rcaeval.common import Case
from eval.rcaeval.splits import (
    leave_one_service_out,
    leave_one_system_out,
    stratified_by_fault,
    system_of,
)

SUITES = ("re2ob", "re2ss", "re2tt")
SERVICES = ("svcA", "svcB")
FAULTS = ("cpu", "mem", "delay")
REPS = ("1", "2")


def mk(suite: str, service: str, fault: str, rep: str) -> Case:
    name = f"{suite}_{service}_{fault}_{rep}"
    return Case(path=Path(name), suite=suite, service=service, fault=fault, rep=rep)


def sample_cases() -> list[Case]:
    return [mk(s, svc, f, r) for s in SUITES for svc in SERVICES for f in FAULTS for r in REPS]


def names(cases) -> set[str]:
    return {c.name for c in cases}


def assert_is_partition(fold, all_cases):
    """train and test must be disjoint and together cover every case."""
    train, test = fold
    assert names(train).isdisjoint(names(test))
    assert names(train) | names(test) == names(all_cases)


# --- system_of -------------------------------------------------------------


def test_system_of_reads_app_from_suite():
    assert system_of(mk("re2ob", "svcA", "cpu", "1")) == "ob"
    assert system_of(mk("re1tt", "svcB", "mem", "2")) == "tt"


# --- leave_one_system_out --------------------------------------------------


def test_loso_one_fold_per_app_and_app_held_out():
    cases = sample_cases()
    folds = leave_one_system_out(cases)

    assert len(folds) == 3  # ob, ss, tt
    for train, test in folds:
        held = {system_of(c) for c in test}
        assert len(held) == 1  # test is exactly one app
        # the held-out app must not leak into training
        assert held.isdisjoint({system_of(c) for c in train})
        assert_is_partition((train, test), cases)


# --- leave_one_service_out -------------------------------------------------


def test_loso_service_holds_out_each_service():
    cases = sample_cases()
    folds = leave_one_service_out(cases)

    assert len(folds) == len(SERVICES)
    for train, test in folds:
        held = {c.service for c in test}
        assert len(held) == 1
        assert held.isdisjoint({c.service for c in train})  # no service leakage
        assert_is_partition((train, test), cases)


# --- stratified_by_fault ---------------------------------------------------


def test_stratified_folds_partition_the_data():
    cases = sample_cases()
    folds = stratified_by_fault(cases, k=3, seed=0)

    assert len(folds) == 3
    # The test halves across folds must exactly partition all cases.
    all_test = set()
    for _, test in folds:
        assert all_test.isdisjoint(names(test))
        all_test |= names(test)
        assert_is_partition((_, test), cases)
    assert all_test == names(cases)


def test_stratified_keeps_each_fault_balanced_in_every_fold():
    cases = sample_cases()  # 12 cases per fault, k=3 -> 4 of each fault per fold
    folds = stratified_by_fault(cases, k=3, seed=0)
    for _, test in folds:
        per_fault = {f: sum(c.fault == f for c in test) for f in FAULTS}
        assert set(per_fault.values()) == {4}


def test_stratified_is_deterministic_and_order_independent():
    cases = sample_cases()
    a = stratified_by_fault(cases, k=3, seed=0)
    b = stratified_by_fault(list(reversed(cases)), k=3, seed=0)  # shuffled input
    # Same seed + same data -> identical test folds, regardless of input order.
    assert [names(t) for _, t in a] == [names(t) for _, t in b]


def test_stratified_rejects_k_below_two():
    with pytest.raises(ValueError):
        stratified_by_fault(sample_cases(), k=1)
