"""Strict state machine for ATON task & command execution."""

from __future__ import annotations

from aton.core.models import RunState

ALLOWED_TRANSITIONS: dict[RunState, set[RunState]] = {
    RunState.RECEIVED: {RunState.PLANNED, RunState.CANCELED},
    RunState.PLANNED: {RunState.POLICY_CHECK, RunState.CANCELED},
    RunState.POLICY_CHECK: {
        RunState.WAIT_APPROVAL,
        RunState.READY,
        RunState.FAILED,
        RunState.CANCELED,
    },
    RunState.WAIT_APPROVAL: {RunState.READY, RunState.CANCELED, RunState.FAILED},
    RunState.READY: {RunState.RUNNING, RunState.CANCELED},
    RunState.RUNNING: {
        RunState.VERIFYING,
        RunState.FAILED,
        RunState.UNKNOWN,
        RunState.CANCELED,
    },
    RunState.VERIFYING: {
        RunState.SUCCEEDED,
        RunState.FAILED,
        RunState.UNKNOWN,
        RunState.COMPENSATED,
    },
    RunState.UNKNOWN: {
        RunState.VERIFYING,
        RunState.SUCCEEDED,
        RunState.FAILED,
        RunState.COMPENSATED,
    },
    RunState.FAILED: {RunState.READY, RunState.COMPENSATED},
    RunState.SUCCEEDED: set(),
    RunState.CANCELED: set(),
    RunState.COMPENSATED: set(),
}


class InvalidStateTransition(ValueError):
    """Raised when a task attempts an illegal lifecycle transition."""


def transition_state(
    current: RunState,
    target: RunState,
    *,
    has_evidence: bool = False,
    supervisor_verified: bool = False,
) -> RunState:
    if target not in ALLOWED_TRANSITIONS.get(current, set()):
        raise InvalidStateTransition(
            f"Transição inválida: {current.value} -> {target.value}"
        )
    if target == RunState.SUCCEEDED:
        if not (has_evidence and supervisor_verified):
            raise InvalidStateTransition(
                "Estado SUCCEEDED exige evidência verificada por supervisor independente."
            )
    return target
