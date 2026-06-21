# app.py
import os
import requests
import gradio as gr

# --- Configuration ---
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"
MISTRAL_MODEL = "mistral-large-latest"

# --- Oulipian Constraints ---
CONSTRAINTS = {
    "Lipogram": "Write a text without using the letter '{param}'.",
    "S+7": "Replace every noun in the text with the seventh noun following it in a dictionary (N+7).",
    "Palindrome": "Rewrite the text so it reads the same forwards and backwards.",
    "Prisoner's Constraint": "Write without letters with ascenders (b,d,f,h,k,l,t) or descenders (g,j,p,q,y).",
    "Beau Présent": "Use only letters found in the name: {param}.",
    "Snowball": "Each line must grow by one word, starting with the first word of the input.",
}

# --- Core Logic ---
def generate_oulipian_text(text: str, constraint: str, param: str = "") -> str:
    if not MISTRAL_API_KEY:
        return "⚠️ Error: Mistral API key not set. Add `MISTRAL_API_KEY` in Hugging Face Spaces secrets."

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
        response = requests.post(MISTRAL_API_URL, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"⚠️ Mistral API Error: {str(e)}"

# --- Gradio Interface ---
def transform_text(text: str, constraint: str, param: str) -> str:
    return generate_oulipian_text(text, constraint, param)

with gr.Blocks(theme=gr.themes.Soft(), title="The New Oulipian Machine") as demo:
    gr.Markdown("""
    # 🖋️ **The New Oulipian Machine**
    *A KI-powered workshop for constraint-based literature, using Mistral's French-trained REST API.*
    """)

    with gr.Row():
        with gr.Column():
            input_text = gr.Textbox(
                label="Source Text",
                placeholder="Enter a sentence or paragraph...",
                lines=4
            )
            constraint = gr.Dropdown(
                choices=list(CONSTRAINTS.keys()),
                value="Lipogram",
                label="Oulipian Constraint"
            )
            param = gr.Textbox(
                label="Parameter (e.g., 'e' for Lipogram, or a name for Beau Présent)",
                placeholder="e"
            )
            submit = gr.Button("Generate", variant="primary")

        with gr.Column():
            output = gr.Markdown(label="Oulipian Output")

    submit.click(
        fn=transform_text,
        inputs=[input_text, constraint, param],
        outputs=output
    )

demo.launch()