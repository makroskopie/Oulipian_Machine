from mistralai.client import MistralClient
from mistralai.models.chat_completion import ChatMessage
import os
import gradio as gr

# --- Configuration ---
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")  # Hugging Face Spaces uses env vars
MISTRAL_MODEL = "mistral-large-latest"  # French-trained corpus preferred

# Initialize Mistral client
mistral_client = MistralClient(api_key=MISTRAL_API_KEY) if MISTRAL_API_KEY else None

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
class OulipianMachine:
    def __init__(self, client, model_name):
        self.client = client
        self.model_name = model_name

    def generate(self, text: str, constraint: str, param: str = "") -> str:
        if not self.client:
            return "⚠️ Error: Mistral API key not set. Add `MISTRAL_API_KEY` in Hugging Face Spaces secrets."

        prompt_template = CONSTRAINTS.get(constraint, "Apply a formal Oulipian constraint.")
        instruction = prompt_template.format(param=param)

        # Mistral-specific chat API format
        messages = [
            ChatMessage(role="user", content=f"""
            You are an Oulipian writer. Follow this constraint strictly:
            **Constraint:** {instruction}
            **Input Text:** {text}

            Task:
            1. Generate the transformed text.
            2. Add a 1-sentence explanation of how the constraint was satisfied.
            """)
        ]

        try:
            response = self.client.chat(
                model=self.model_name,
                messages=messages,
                temperature=0.7  # Balances creativity and constraint adherence
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"⚠️ Mistral API Error: {str(e)}"

# Initialize the machine
machine = OulipianMachine(mistral_client, MISTRAL_MODEL) if mistral_client else None

# --- Gradio Interface ---
def transform_text(text: str, constraint: str, param: str) -> str:
    if not machine:
        return "⚠️ Mistral client not initialized. Check your API key."
    return machine.generate(text, constraint, param)

# Build the UI
with gr.Blocks(theme=gr.themes.Soft(), title="The New Oulipian Machine") as demo:
    gr.Markdown("""
    # 🖋️ **The New Oulipian Machine**
    *A KI-powered workshop for constraint-based literature, using Mistral's French-trained models.*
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

# Launch for Hugging Face Spaces
demo.launch()