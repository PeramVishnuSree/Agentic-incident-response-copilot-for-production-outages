"""Deterministic, leakage-aware train/test splits for RCAEval experiments (V1).

Why this file exists
--------------------
Ordinary k-fold cross-validation holds out *cases*, but in RCAEval the same
faulted service (e.g. ``cartservice``) and the same microservice app appear in
both the training and the test fold. A ranker can then "recognise" a service it
has already seen instead of generalising. Reviewers call this leakage, and it
silently inflates every accuracy number (findings #2 and #5 on the roadmap).

This module provides three splits that each hold out a whole *group*:

* ``leave_one_system_out``  -- train on 2 apps, test on the 3rd (ob / ss / tt).
* ``leave_one_service_out`` -- hold out every case whose faulted service matches,
  so no service is in both train and test.
* ``stratified_by_fault``   -- a seeded k-fold that keeps each fault type's
  proportion roughly equal across folds (for in-distribution reporting only).

Every split depends only on ``Case`` identity (suite / service / fault), never on
the raw telemetry, so the splits are fully reproducible and can be unit-tested
without the dataset on disk.
"""

from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence

from eval.rcaeval.common import Case

# A fold is a (training cases, test cases) pair.
Fold = tuple[list[Case], list[Case]]


def system_of(case: Case) -> str:
    """Return the microservice app a case belongs to: ``'ob'``, ``'ss'`` or ``'tt'``.

    RCAEval encodes the app in the last two characters of the suite id, e.g.
    ``re2ob`` -> ``ob`` (Online Boutique), ``re2ss`` -> ``ss`` (Sock Shop),
    ``re2tt`` -> ``tt`` (Train Ticket).
    """
    return case.suite[-2:]


def _sorted(cases: Iterable[Case]) -> list[Case]:
    """Stable ordering by case name so every split is independent of input order."""
    return sorted(cases, key=lambda c: c.name)


def _leave_one_group_out(cases: Sequence[Case], key: Callable[[Case], str]) -> list[Fold]:
    """Generic leave-one-group-out: one fold per distinct value of ``key(case)``.

    For each group ``g`` the test fold is every case with ``key == g`` and the
    train fold is everything else. Folds are ordered by group name so the output
    is deterministic.
    """
    ordered = _sorted(cases)
    groups: dict[str, list[Case]] = defaultdict(list)
    for c in ordered:
        groups[key(c)].append(c)

    folds: list[Fold] = []
    for g in sorted(groups):
        test = groups[g]
        train = [c for c in ordered if key(c) != g]
        folds.append((train, test))
    return folds


def leave_one_system_out(cases: Sequence[Case]) -> list[Fold]:
    """Train on all-but-one microservice app, test on the held-out app.

    Answers "does the method work on a system it has never seen?" -- the
    strongest generalisation test in RCAEval (3 apps -> up to 3 folds).
    """
    return _leave_one_group_out(cases, system_of)


def leave_one_service_out(cases: Sequence[Case]) -> list[Fold]:
    """Hold out one faulted service at a time; it never appears in training.

    Answers "does the method generalise to a service whose failures it has not
    seen?" This is the split that closes the leakage in finding #5.
    """
    return _leave_one_group_out(cases, lambda c: c.service)


def stratified_by_fault(cases: Sequence[Case], k: int = 5, seed: int = 0) -> list[Fold]:
    """Seeded k-fold that preserves each fault type's share in every fold.

    This is the *in-distribution* split (same apps and services in train and
    test): report it alongside the held-out splits above, never as the headline
    generalisation number.

    Cases within each fault type are shuffled with a fixed seed and dealt
    round-robin into ``k`` folds, so fault proportions stay balanced and the
    result is byte-for-byte identical on every run with the same seed.
    """
    if k < 2:
        raise ValueError("k must be at least 2")

    rng = random.Random(seed)
    by_fault: dict[str, list[Case]] = defaultdict(list)
    for c in _sorted(cases):
        by_fault[c.fault].append(c)

    # Assign every case a fold index, balanced within each fault type.
    fold_of: dict[str, int] = {}
    for fault in sorted(by_fault):
        group = by_fault[fault][:]
        rng.shuffle(group)
        for i, c in enumerate(group):
            fold_of[c.name] = i % k

    ordered = _sorted(cases)
    folds: list[Fold] = []
    for f in range(k):
        test = [c for c in ordered if fold_of[c.name] == f]
        train = [c for c in ordered if fold_of[c.name] != f]
        folds.append((train, test))
    return folds
