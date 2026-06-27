# app.py
import os
import logging
from typing import Optional
from functools import lru_cache
import requests
import gradio as gr

# --- Logging Configuration ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# --- Configuration ---
MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"
MISTRAL_MODEL = "mistral-large-latest"

# --- Environment Validation ---
def validate_environment() -> str:
    """Validiert Umgebungsvariablen beim Start."""
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        raise ValueError(
            "MISTRAL_API_KEY ist erforderlich! "
            "Füge sie in den Hugging Face Space Secrets hinzu."
        )
    return api_key

MISTRAL_API_KEY = validate_environment()

# --- Oulipian Constraints ---
CONSTRAINTS = {
    "Lipogram": "Write a text without using the letter '{param}'.",
    "S+7": "Replace every noun in the text with the seventh noun following it in a dictionary (N+7).",
    "Palindrome": "Rewrite the text so it reads the same forwards and backwards.",
    "Prisoner's Constraint": "Write without letters with ascenders (b,d,f,h,k,l,t) or descenders (g,j,p,q,y).",
    "Beau Présent": "Use only letters found in the name: {param}.",
    "Snowball": "Each line must grow by one word, starting with the first word of the input.",
}

CONSTRAINT_DESCRIPTIONS = {
    "Lipogram": "Schreibt einen Text ohne einen bestimmten Buchstaben.",
    "S+7": "Ersetzt jedes Substantiv durch das 7. folgende Substantiv im Wörterbuch.",
    "Palindrome": "Schreibt den Text so, dass er vorwärts und rückwärts gleich gelesen wird.",
    "Prisoner's Constraint": "Schreibt ohne Buchstaben mit Oberlängen (b,d,f,h,k,l,t) oder Unterlängen (g,j,p,q,y).",
    "Beau Présent": "Verwendet nur Buchstaben, die im Namen {param} vorkommen.",
    "Snowball": "Jede Zeile muss um ein Wort wachsen, beginnend mit dem ersten Wort des Inputs.",
}

# --- Core Logic ---
@lru_cache(maxsize=100)
def generate_oulipian_text(text: str, constraint: str, param: str = "") -> str:
    """Generiert Text mit Oulipo-Constraint."""
    if not text.strip():
        return "⚠️ Bitte gib einen Text ein."

    prompt_template = CONSTRAINTS.get(constraint, "Apply a formal Oulipian constraint.")
    instruction = prompt_template.format(param=param)

    payload = {
        "model": MISTRAL_MODEL,
        "messages": [
            {
                "role": "user",
                "content": f"""
                You are an Oulipian writer. Follow this constraint strictly:
                **Constraint:** {instruction}
                **Input Text:** {text}

                Task:
                1. Generate the transformed text.
                2. Add a 1-sentence explanation of how the constraint was satisfied.
                """
            }
        ],
        "temperature": 0.7,
    }

    headers = {
        "Authorization": f"Bearer {MISTRAL_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        logger.info(f"Generiere Text mit Constraint: {constraint}, Param: {param}")
        response = requests.post(
            MISTRAL_API_URL,
            json=payload,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        if "choices" not in data or not data["choices"]:
            logger.error("Ungültige API-Antwort: Keine Choices gefunden")
            return "❌ Ungültige API-Antwort: Keine Choices gefunden"

        result = data["choices"][0]["message"]["content"]
        logger.info("Text erfolgreich generiert")
        return result

    except requests.exceptions.Timeout:
        logger.error("Timeout bei API-Anfrage")
        return "⏱️ Timeout: Die Anfrage dauerte zu lange."
    except requests.exceptions.RequestException as e:
        logger.error(f"API-Fehler: {str(e)}")
        return f"❌ API-Fehler: {str(e)}"
    except Exception as e:
        logger.error(f"Unbekannter Fehler: {str(e)}")
        return f"❌ Unbekannter Fehler: {str(e)}"

# --- Gradio Interface ---
def transform_text(text: str, constraint: str, param: str) -> tuple[str, str]:
    """Transformiert Text mit Oulipo-Constraint und gibt Ergebnis + Status zurück."""
    try:
        result = generate_oulipian_text(text, constraint, param)
        return result, "✅ Fertig!"
    except Exception as e:
        return f"❌ Fehler: {str(e)}", "❌ Fehlgeschlagen"

# --- UI Setup ---
with gr.Blocks(theme=gr.themes.Soft(), title="The New Oulipian Machine") as demo:
    gr.Markdown("""
    # 🤖 **The New Oulipian Machine**
    *Eine KI-gestützte Werkstatt für constraint-basierte Literatur, inspiriert von der Oulipo-Gruppe.*
    *Uses Mistral's French-trained REST API.*
    """)

    with gr.Row():
        with gr.Column():
            input_text = gr.Textbox(
                label="Quelltext",
                placeholder="Gib einen Satz oder Absatz ein...",
                lines=4
            )
            constraint = gr.Dropdown(
                choices=list(CONSTRAINTS.keys()),
                value="Lipogram",
                label="Oulipian Constraint",
                info="Wähle eine Oulipo-Technik aus"
            )
            param = gr.Textbox(
                label="Parameter (z.B. 'e' für Lipogram oder ein Name für Beau Présent)",
                placeholder="e",
                info="Optional: Abhängig vom gewählten Constraint"
            )
            submit = gr.Button("Generieren", variant="primary")

        with gr.Column():
            output = gr.Markdown(label="Oulipian Output")
            status = gr.Textbox(
                label="Status",
                interactive=False,
                visible=True,
                value="✨ Bereit für Input!"
            )

    # Constraint-Beschreibungen als Markdown
    with gr.Accordion("📖 Constraint-Beschreibungen", open=False):
        gr.Markdown("""
        | **Constraint** | **Beschreibung** | **Parameter** |
        |----------------|------------------|---------------|
        | **Lipogram** | Text ohne bestimmten Buchstaben | Buchstabe (z.B. "e") |
        | **S+7** | Jedes Substantiv wird durch das 7. folgende ersetzt | - |
        | **Palindrome** | Text liest sich vorwärts/rückwärts gleich | - |
        | **Prisoner's Constraint** | Ohne Buchstaben mit Ober-/Unterlängen | - |
        | **Beau Présent** | Nur Buchstaben aus dem Namen | Name (z.B. "Oulipo") |
        | **Snowball** | Jede Zeile wächst um ein Wort | - |
        """)

    submit.click(
        fn=transform_text,
        inputs=[input_text, constraint, param],
        outputs=[output, status]
    )

    # Beispiele hinzufügen
    gr.Examples(
        examples=[
            ["Schreibe einen kurzen Satz über die Oulipo-Gruppe.", "Lipogram", "e"],
            ["Die Katze schläft auf dem Sofa.", "Palindrome", ""],
            ["Dies ist ein Testtext.", "S+7", ""],
        ],
        inputs=[input_text, constraint, param],
        outputs=output,
        fn=transform_text,
        cache_examples=True,
    )

if __name__ == "__main__":
    demo.launch()
