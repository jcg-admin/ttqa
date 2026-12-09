"""Verificación de las reglas mecánicas de mensajes Git."""

import pytest

from tools.cloud.commit_message import violations


def test_message_with_subject_and_body():
    assert violations("Restore verified checkpoint\n\nKeep migration evidence local.\n") == []


@pytest.mark.parametrize(
    ("message", "rule"),
    [
        ("", "subject"),
        ("restore checkpoint\n\nExplain why.", "capitalization"),
        ("Restore checkpoint.\n\nExplain why.", "period"),
        ("R" * 51 + "\n\nExplain why.", "subject_length"),
        ("Restore checkpoint\nExplain why.", "separator"),
        ("Restore checkpoint\n\n", "body"),
        ("Restore checkpoint\n\n" + "x" * 73, "body_length"),
        ("feat: Restore checkpoint\n\nExplain why.", "conventional"),
        ("Restore checkpoint\n\nWhy.\n\nCo-authored-by: Codex <a@b>", "assistant_credit"),
    ],
)
def test_rejects_mechanical_violation(message, rule):
    assert rule in violations(message)
