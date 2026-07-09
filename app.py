# --- Force-install dependencies at startup ---
import subprocess
import sys
subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "--root-user-action=ignore", "matplotlib", "seaborn", "pandas", "requests", "gradio", "spacy", "graphviz"])
subprocess.check_call([sys.executable, "-m", "spacy", "download", "fr_core_news_sm"])

# --- Core Imports ---
import os
import requests
import gradio as gr
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from collections import Counter
import re
import json
from datetime import datetime
import spacy
from graphviz import Digraph

# --- Configuration ---
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"
MISTRAL_MODEL = "mistral-large-latest"

# Load French NLP model for S+7
try:
    nlp = spacy.load("fr_core_news_sm")
except:
    nlp = None

# --- Custom Dictionaries for S+7 ---
CUSTOM_DICTIONARIES = {
    "default": [
        "le", "la", "un", "une", "de", "des", "et", "à", "au", "en", "pour", "par", "avec",
        "chat", "chien", "oiseau", "arbre", "maison", "livre", "vin", "pain", "fromage"
    ]
}

def load_custom_dictionary(file_path: str) -> list:
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        words = re.findall(r'\b\w+\b', text.lower())
        return list(set(words))
    except:
        return CUSTOM_DICTIONARIES["default"]

OULIPO_INTRO = """
# 📜 **The New Oulipian Machine**
Founded in **1960** by **Raymond Queneau** and **François Le Lionnais**, Oulipo treats literature as a **combinatorial game**.
This tool bridges **probabilistic AI** (Mistral) with **deterministic constraints**.

### Et un AUTEUR oulipien, c’est quoi ?
C’est *"un rat qui construit lui-même le labyrinthe dont il se propose de sortir"*.
Un labyrinthe de quoi ? De mots, de sons, de phrases, de paragraphes, de chapitres, de livres, de bibliothèques, de prose, de poésie, et tout ça...
[ꡌ‍ꡙ‍ꡚ‍🐁](https://oulipo.net/oulipiens/O)
"""
# --- Constraints (Simplified Prompts) ---
CONSTRAINTS = {
    "Lipogram": {
        "prompt": "Write a creative text without using the letter '{param}'. Focus on maintaining natural flow and meaning.",
        "description": "🔤 Exclude one letter. Example: Georges Perec's *La Disparition* avoids 'e' entirely.",
        "param_placeholder": "e (or any letter)",
        "param_example": "e",
        "link": "https://www.oulipo.net/contraintes#lipogramme"
    },
    "S+7": {
        "prompt": "Replace every noun in this text with the 7th noun that follows it in a dictionary. First identify all nouns, then perform the replacement.",
        "description": "📖 Replace nouns with the 7th following noun in a dictionary.",
        "param_placeholder": "Leave empty",
        "param_example": "",
        "link": "https://www.oulipo.net/contraintes#splus7"
    },
    "Palindrome": {
        "prompt": "Rewrite this text so it reads the same forwards and backwards. Maintain as much of the original meaning as possible.",
        "description": "🔄 Text reads identically backward. Example: 'madam' or 'A man a plan a canal Panama'.",
        "param_placeholder": "Leave empty",
        "param_example": "",
        "link": "https://www.oulipo.net/contraintes#palindrome"
    },
    "Prisoner's Constraint": {
        "prompt": "Write a text without using any letters with ascenders (b,d,f,h,k,l,t) or descenders (g,j,p,q,y). Only use: a,c,e,i,m,n,o,r,s,u,v,w,x,z.",
        "description": "🚫 No letters with ascenders/descenders. Only use: a,c,e,i,m,n,o,r,s,u,v,w,x,z.",
        "param_placeholder": "Leave empty",
        "param_example": "",
        "link": "https://www.oulipo.net/contraintes#contrainte_du_prisonnier"
    },
    "Beau Présent": {
        "prompt": "Rewrite this text using ONLY the letters found in the word '{param}'. Be creative with the limited letters!",
        "description": "🎨 Use only letters from a given word. Example: For 'Oulipo', only use O,U,L,I,P.",
        "param_placeholder": "Oulipo (or any word)",
        "param_example": "Oulipo",
        "link": "https://www.oulipo.net/contraintes#beau_present"
    },
    "Snowball": {
        "prompt": "Write a text where each line grows by exactly one word, starting with the first word of the input. Maintain coherence.",
        "description": "❄️ Each line grows by one word. Example: 'Oulipo' → 'Oulipo is' → 'Oulipo is fun'.",
        "param_placeholder": "Leave empty",
        "param_example": "",
        "link": "https://www.oulipo.net/contraintes#boule_de_neige"
    }
}

CONSTRAINT_NAMES = list(CONSTRAINTS.keys())

# --- Examples ---
EXAMPLES = {
    "Lipogram": {"text": "The quick brown fox jumps over the lazy dog.", "param": "e"},
    "S+7": {"text": "Le chat noir boit du lait.", "param": ""},
    "Palindrome": {"text": "A man a plan a canal Panama.", "param": ""},
    "Prisoner's Constraint": {"text": "A man a plan a canal.", "param": ""},
    "Beau Présent": {"text": "Oulipo is fun!", "param": "Oulipo"},
    "Snowball": {"text": "Oulipo\nOulipo is\nOulipo is fun", "param": ""}
}

# --- Custom Theme ---
custom_theme = gr.themes.Soft(
    primary_hue="indigo",
    secondary_hue="orange",
    neutral_hue="slate",
    font=[gr.themes.GoogleFont("Playfair Display"), "ui-sans-serif"],
).set(
    button_primary_background_fill="*primary_500",
    button_primary_background_fill_hover="*primary_600",
)

# --- Simplified Core Logic ---
def generate_oulipian_text(text: str, constraint: str, param: str = "") -> str:
    """Generate text with a single pass - no strict validation loops"""
    if not MISTRAL_API_KEY:
        return "⚠️ Error: Mistral API key not set. Add `MISTRAL_API_KEY` in Hugging Face Spaces secrets."

    constraint_data = CONSTRAINTS.get(constraint, {})
    prompt_template = constraint_data.get("prompt", "Apply a formal Oulipian constraint.")
    instruction = prompt_template.format(param=param)

    payload = {
        "model": MISTRAL_MODEL,
        "messages": [
            {
                "role": "user",
                "content": f"""
                You are an expert Oulipian writer. Follow this constraint creatively:
                **Constraint:** {instruction}
                **Input Text:** {text}

                Generate a transformed version that:
                1. Follows the constraint as closely as possible
                2. Maintains the original meaning and spirit
                3. Is creative and natural-sounding
                """
            }
        ],
        "temperature": 0.9,  # Higher temperature for more creativity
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

def apply_s7_deterministic(text: str, dictionary: list) -> str:
    """Deterministic S+7 implementation"""
    if not nlp:
        return "⚠️ spaCy French model not loaded."

    doc = nlp(text)
    words = text.split()
    result = []

    for token in doc:
        if token.pos_ == "NOUN":
            noun = token.text.lower()
            if noun in dictionary:
                idx = dictionary.index(noun)
                new_idx = min(idx + 7, len(dictionary) - 1)
                result.append(dictionary[new_idx])
            else:
                result.append(token.text)
        else:
            result.append(token.text)

    return " ".join(result)

def generate_s7_text(text: str, dictionary_name: str = "default") -> str:
    dictionary = CUSTOM_DICTIONARIES.get(dictionary_name, CUSTOM_DICTIONARIES["default"])
    return apply_s7_deterministic(text, dictionary)

# --- Analysis Functions (Non-blocking) ---
def analyze_constraint(text: str, constraint: str, param: str = "") -> str:
    """Analyze without blocking generation - just provide feedback"""
    analysis = ""

    if constraint == "Lipogram":
        forbidden_letter = param.lower()
        count = text.lower().count(forbidden_letter)
        if count == 0:
            analysis = f"✅ **Lipogram**: No '{forbidden_letter}' found!"
        else:
            analysis = f"ℹ️ **Lipogram**: Contains {count} '{forbidden_letter}'s (Oulipo would revise this)"

    elif constraint == "Palindrome":
        cleaned = re.sub(r'[^a-zA-Z0-9]', '', text).lower()
        is_palindrome = cleaned == cleaned[::-1]
        analysis = f"✅ **Palindrome**: {'Perfect!' if is_palindrome else 'Not quite - try revising'}"

    elif constraint == "Prisoner's Constraint":
        forbidden = {'b', 'd', 'f', 'h', 'k', 'l', 't', 'g', 'j', 'p', 'q', 'y'}
        invalid = set(c.lower() for c in text if c.isalpha()) & forbidden
        analysis = f"✅ **Prisoner's**: {'Valid!' if not invalid else f'Contains: {", ".join(sorted(invalid))}'}"

    elif constraint == "Beau Présent":
        allowed = set(param.lower())
        invalid = set(c.lower() for c in text if c.isalpha()) - allowed
        analysis = f"✅ **Beau Présent**: {'Valid!' if not invalid else f'Contains: {", ".join(sorted(invalid))}'}"

    elif constraint == "Snowball":
        lines = text.split('\n')
        valid = all(len(line.split()) == i+1 for i, line in enumerate(lines))
        analysis = f"✅ **Snowball**: {'Perfect!' if valid else 'Line lengths need adjustment'}"

    elif constraint == "S+7":
        analysis = "✅ **S+7**: Applied deterministically using dictionary"
    else:
        analysis = "✅ **Constraint**: Applied creatively"

    return analysis

def plot_letter_frequency(text: str, constraint: str, param: str = "") -> plt.Figure:
    if constraint == "Lipogram":
        letters = [c.lower() for c in text if c.isalpha()]
        if not letters:
            return None
        freq = Counter(letters)
        df = pd.DataFrame.from_dict(freq, orient='index').reset_index()
        df.columns = ['Letter', 'Count']

        plt.figure(figsize=(10, 4))
        sns.barplot(data=df, x='Letter', y='Count', color='skyblue')
        plt.axhline(0, color='red', linestyle='--')
        plt.title(f"Letter Frequency (Avoiding: '{param}')")
        plt.xticks(rotation=45)
        plt.tight_layout()
        return plt.gcf()
    return None

# --- Gradio Interface ---
def transform_text(text: str, constraint: str, param: str) -> tuple:
    if constraint == "S+7":
        output_text = generate_s7_text(text, param if param else "default")
        analysis = analyze_constraint(output_text, constraint, param)
    else:
        output_text = generate_oulipian_text(text, constraint, param)
        analysis = analyze_constraint(output_text, constraint, param)

    plot = plot_letter_frequency(output_text, constraint, param)
    return output_text, analysis, plot

def chain_transform(text: str, constraints: str, params: str) -> tuple:
    constraints_list = [c.strip() for c in constraints.split(",")]
    params_list = [p.strip() for p in params.split(",")]

    if len(constraints_list) != len(params_list):
        return "⚠️ Error: Number of constraints and parameters must match.", None

    current_text = text
    for constraint, param in zip(constraints_list, params_list):
        if constraint == "S+7":
            current_text = generate_s7_text(current_text, param if param else "default")
        else:
            current_text = generate_oulipian_text(current_text, constraint, param)

    # Analyze final result
    analysis = analyze_constraint(current_text, constraints_list[-1], params_list[-1])
    plot = plot_letter_frequency(current_text, constraints_list[-1], params_list[-1])
    return current_text, analysis, plot

def load_example(constraint: str) -> tuple:
    example = EXAMPLES.get(constraint, {"text": "", "param": ""})
    return example["text"], example["param"]

def get_constraint_info(constraint: str) -> str:
    data = CONSTRAINTS.get(constraint, {})
    return f"""
### {constraint}
**What it does:** {data.get('description', 'No description')}

**How to use:**
- Parameter: {data.get('param_placeholder', 'None')}
- Example: `{data.get('param_example', '')}`

**Learn more:** [Oulipo Official]({data.get('link', '#')})
"""

def update_param_placeholder(constraint: str) -> str:
    return CONSTRAINTS.get(constraint, {}).get("param_placeholder", "Leave empty")

# --- Build the App ---
with gr.Blocks(title="The New Oulipian Machine", theme=custom_theme) as demo:
    gr.Markdown(OULIPO_INTRO)

    with gr.Tabs():
        # Single Constraint Tab
        with gr.Tab("🖋️ Single Constraint"):
            with gr.Row():
                with gr.Column():
                    input_text = gr.Textbox(
                        label="Your Text",
                        placeholder="Enter any text...",
                        lines=4,
                        info="Try: 'The quick brown fox...' for Lipogram"
                    )
                    with gr.Row():
                        constraint = gr.Dropdown(
                            choices=CONSTRAINT_NAMES,
                            value="Lipogram",
                            label="Constraint"
                        )
                        load_btn = gr.Button("📖 Load Example")
                    param = gr.Textbox(label="Parameter (if needed)", placeholder="e")
                    with gr.Row():
                        info_btn = gr.Button("ℹ️")
                        submit = gr.Button("✨ Generate", variant="primary")
                    constraint_info = gr.Markdown(visible=False)

                with gr.Column():
                    output = gr.Markdown(label="Oulipian Text")
                    analysis = gr.Markdown(label="Analysis")
                    plot = gr.Plot(label="Visualization")

            # Event handlers
            info_btn.click(
                fn=get_constraint_info,
                inputs=constraint,
                outputs=constraint_info
            ).then(lambda: gr.Markdown(visible=True), outputs=constraint_info)

            constraint.change(
                fn=update_param_placeholder,
                inputs=constraint,
                outputs=param
            )

            load_btn.click(
                fn=load_example,
                inputs=constraint,
                outputs=[input_text, param]
            )

            submit.click(
                fn=transform_text,
                inputs=[input_text, constraint, param],
                outputs=[output, analysis, plot]
            )

        # Constraint Chaining Tab
        with gr.Tab("🔗 Chain Constraints"):
            with gr.Row():
                with gr.Column():
                    chain_input = gr.Textbox(
                        label="Your Text",
                        placeholder="Enter text...",
                        lines=4
                    )
                    chain_constraints = gr.Textbox(
                        label="Constraints (comma-separated)",
                        placeholder="Lipogram,Palindrome"
                    )
                    chain_params = gr.Textbox(
                        label="Parameters (comma-separated)",
                        placeholder="e,"
                    )
                    chain_submit = gr.Button("✨ Generate Chain", variant="primary")

                with gr.Column():
                    chain_output = gr.Markdown(label="Chained Result")
                    chain_analysis = gr.Markdown(label="Analysis")
                    chain_plot = gr.Plot(label="Visualization")

            chain_submit.click(
                fn=chain_transform,
                inputs=[chain_input, chain_constraints, chain_params],
                outputs=[chain_output, chain_analysis, chain_plot]
            )

        # Dictionary Upload Tab
        with gr.Tab("📚 Custom Dictionary"):
            with gr.Row():
                with gr.Column():
                    dict_name = gr.Textbox(label="Dictionary Name", placeholder="my_corpus")
                    dict_file = gr.File(label="Upload Text File")
                    upload_btn = gr.Button("Upload", variant="primary")
                with gr.Column():
                    upload_status = gr.Markdown()

            def upload_dict(name: str, file: str) -> str:
                if not file:
                    return "⚠️ No file selected"
                try:
                    words = load_custom_dictionary(file)
                    CUSTOM_DICTIONARIES[name] = words
                    return f"✅ Uploaded {len(words)} words as '{name}'"
                except Exception as e:
                    return f"⚠️ Error: {str(e)}"

            upload_btn.click(
                fn=upload_dict,
                inputs=[dict_name, dict_file],
                outputs=upload_status
            )

demo.launch()
