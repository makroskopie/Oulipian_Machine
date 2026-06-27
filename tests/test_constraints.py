"""Tests für Oulipo-Constraints und Konfiguration."""
import pytest
from app import CONSTRAINTS, CONSTRAINT_DESCRIPTIONS


class TestConstraints:
    """Testet die Constraint-Definitionen."""

    def test_all_constraints_exist(self):
        """Prüft, dass alle erwarteten Constraints vorhanden sind."""
        expected_constraints = [
            "Lipogram",
            "S+7",
            "Palindrome",
            "Prisoner's Constraint",
            "Beau Présent",
            "Snowball"
        ]
        for constraint in expected_constraints:
            assert constraint in CONSTRAINTS, f"Constraint {constraint} fehlt"

    def test_constraints_have_valid_templates(self):
        """Prüft, dass alle Constraints gültige Vorlagen haben."""
        for constraint, template in CONSTRAINTS.items():
            assert isinstance(template, str), f"Template für {constraint} ist keine Zeichenkette"
            assert len(template) > 0, f"Template für {constraint} ist leer"

    def test_constraints_with_params(self):
        """Prüft, dass Constraints mit Parametern {param} enthalten."""
        constraints_with_params = ["Lipogram", "Beau Présent"]
        for constraint in constraints_with_params:
            template = CONSTRAINTS[constraint]
            assert "{param}" in template, f"{constraint} sollte {{param}} enthalten"

    def test_constraints_without_params(self):
        """Prüft, dass Constraints ohne Parameter kein {param} enthalten."""
        constraints_without_params = ["S+7", "Palindrome", "Prisoner's Constraint", "Snowball"]
        for constraint in constraints_without_params:
            template = CONSTRAINTS[constraint]
            assert "{param}" not in template, f"{constraint} sollte kein {{param}} enthalten"


class TestConstraintDescriptions:
    """Testet die Constraint-Beschreibungen."""

    def test_all_descriptions_exist(self):
        """Prüft, dass alle Constraints Beschreibungen haben."""
        for constraint in CONSTRAINTS.keys():
            assert constraint in CONSTRAINT_DESCRIPTIONS, \
                f"Beschreibung für {constraint} fehlt"

    def test_descriptions_are_non_empty(self):
        """Prüft, dass alle Beschreibungen nicht leer sind."""
        for constraint, description in CONSTRAINT_DESCRIPTIONS.items():
            assert isinstance(description, str), \
                f"Beschreibung für {constraint} ist keine Zeichenkette"
            assert len(description) > 0, \
                f"Beschreibung für {constraint} ist leer"
