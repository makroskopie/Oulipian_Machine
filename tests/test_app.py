"""Tests für die Hauptanwendung."""
import pytest
import os
from unittest.mock import patch, MagicMock
from app import generate_oulipian_text, validate_environment


class TestEnvironmentValidation:
    """Testet die Umgebungsvalidierung."""

    @patch.dict(os.environ, {"MISTRAL_API_KEY": "test_key_123"})
    def test_validate_environment_with_key(self):
        """Testet, dass die Validierung mit API-Key erfolgreich ist."""
        result = validate_environment()
        assert result == "test_key_123"

    @patch.dict(os.environ, {}, clear=True)
    def test_validate_environment_without_key(self):
        """Testet, dass die Validierung ohne API-Key einen Fehler wirft."""
        with pytest.raises(ValueError) as excinfo:
            validate_environment()
        assert "MISTRAL_API_KEY ist erforderlich" in str(excinfo.value)


class TestGenerateOulipianText:
    """Testet die Textgenerierungsfunktion."""

    @patch.dict(os.environ, {"MISTRAL_API_KEY": "test_key_123"})
    @patch('app.requests.post')
    def test_generate_with_empty_text(self, mock_post):
        """Testet, dass leerer Text eine Fehlermeldung zurückgibt."""
        result = generate_oulipian_text("", "Lipogram", "e")
        assert "Bitte gib einen Text ein" in result

    @patch.dict(os.environ, {"MISTRAL_API_KEY": "test_key_123"})
    @patch('app.requests.post')
    def test_generate_with_valid_input(self, mock_post):
        """Testet die Generierung mit gültigem Input."""
        # Mock der API-Antwort
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{
                "message": {
                    "content": "Test output"
                }
            }]
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = generate_oulipian_text("Test input", "Lipogram", "e")
        assert result == "Test output"

    @patch.dict(os.environ, {"MISTRAL_API_KEY": "test_key_123"})
    @patch('app.requests.post')
    def test_generate_with_api_error(self, mock_post):
        """Testet die Fehlerbehandlung bei API-Problemen."""
        mock_post.side_effect = Exception("API Error")
        result = generate_oulipian_text("Test input", "Lipogram", "e")
        assert "Fehler" in result or "Error" in result

    @patch.dict(os.environ, {"MISTRAL_API_KEY": "test_key_123"})
    @patch('app.requests.post')
    def test_generate_with_timeout(self, mock_post):
        """Testet die Fehlerbehandlung bei Timeout."""
        import requests
        mock_post.side_effect = requests.exceptions.Timeout("Timeout")
        result = generate_oulipian_text("Test input", "Lipogram", "e")
        assert "Timeout" in result

    @patch.dict(os.environ, {"MISTRAL_API_KEY": "test_key_123"})
    @patch('app.requests.post')
    def test_generate_with_invalid_response(self, mock_post):
        """Testet die Fehlerbehandlung bei ungültiger API-Antwort."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"error": "Invalid response"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = generate_oulipian_text("Test input", "Lipogram", "e")
        assert "Ungültige API-Antwort" in result
