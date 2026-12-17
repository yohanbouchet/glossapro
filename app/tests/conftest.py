"""Outils communs à tous les tests, et rapport des résultats.

Fichier : app/tests/conftest.py
Rôle : donne l'adresse du service aux tests, et écrit le tableau des
       résultats sur la page de l'exécution GitHub.
Utilise : SERVICE_URL (donnée par le pipeline) et GITHUB_STEP_SUMMARY (le
          fichier que GitHub affiche en bas de la page, « job summary »).
Utilisé par : pytest, qui lit ce fichier automatiquement.
"""

import os
from pathlib import Path

import pytest

OUTCOMES = ("passed", "failed", "error", "skipped")


@pytest.fixture(scope="session")
def service_url():
    return os.environ["SERVICE_URL"]


def pytest_terminal_summary(terminalreporter) -> None:
    """Appelée par pytest à la fin des tests, réussis ou non."""
    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    rows = [
        (outcome, report)
        for outcome in OUTCOMES
        for report in terminalreporter.stats.get(outcome, [])
    ]
    if not summary_file or not rows:
        return

    # Le nom du dossier donne le type de tests : unit, integration ou e2e.
    suite = Path(rows[0][1].nodeid.split("::")[0]).parent.name
    passed = sum(outcome == "passed" for outcome, _ in rows)
    seconds = sum(report.duration for _, report in rows)
    lines = [
        f"### {suite} tests: {passed} passed out of {len(rows)}"
        f" ({seconds:.2f} s)",
        "",
        "| Test | Result | Details |",
        "|---|---|---|",
    ]
    for outcome, report in rows:
        name = report.nodeid.split("::")[-1].replace("|", "\\|")
        # Précisions ajoutées par un test avec « record_property ».
        details = ", ".join(str(value) for _, value in report.user_properties)
        lines.append(f"| `{name}` | {outcome} | {details} |")
    with open(summary_file, "a", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n\n")
