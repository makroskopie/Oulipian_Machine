---
title: Oulipo
emoji: 📝
colorFrom: green
colorTo: purple
sdk: gradio
sdk_version: 6.19.0
python_version: '3.13'
app_file: app.py
pinned: false
short_description: The New Oulipian Machine - KI-gestützte Oulipo-Werkstatt
---

# 🤖 **The New Oulipian Machine**

*Eine KI-gestützte Werkstatt für constraint-basierte Literatur, inspiriert von der **Oulipo-Gruppe** (Ouvroir de Littérature Potentielle). Diese App nutzt die Mistral-API, um Texte nach klassischen Oulipo-Regeln zu transformieren.*

[![Test](https://github.com/makroskopie/Oulipian_Machine/actions/workflows/test.yml/badge.svg)](https://github.com/makroskopie/Oulipian_Machine/actions/workflows/test.yml)

---

## ✨ Features

- **6 Oulipo-Constraints** zur Auswahl
- **Mistral-API-Integration** für hochwertige Textgenerierung
- **Einfache Gradio-UI** mit Echtzeit-Vorschau
- **Caching** für häufige Anfragen
- **Umfassende Fehlerbehandlung** und Statusmeldungen
- **Beispiele** für schnelles Ausprobieren

---

## 📖 Oulipo-Constraints

| **Constraint** | **Beschreibung** | **Parameter** | **Beispiel** |
|----------------|------------------|---------------|--------------|
| **Lipogram** | Text ohne bestimmten Buchstaben | Buchstabe (z.B. "e") | "Schreibe ohne e" → "Schreib ohne e" |
| **S+7** | Jedes Substantiv wird durch das 7. folgende im Wörterbuch ersetzt | - | "Haus" → "Himmel" |
| **Palindrome** | Text liest sich vorwärts und rückwärts gleich | - | "Anna" |
| **Prisoner's Constraint** | Ohne Buchstaben mit Oberlängen (b,d,f,h,k,l,t) oder Unterlängen (g,j,p,q,y) | - | "a c e i m n o r s u v w x z" |
| **Beau Présent** | Nur Buchstaben, die im Namen vorkommen | Name (z.B. "Oulipo") | "Oulipo" → nur o,u,l,i,p |
| **Snowball** | Jede Zeile wächst um ein Wort | - | "Ich\nIch bin\nIch bin hier" |

---

## 🚀 Schnellstart

### Hugging Face Space

1. **Space erstellen**: [Neuen Space erstellen](https://huggingface.co/new-space) mit Gradio SDK
2. **Repository verbinden**: Dieses Repository auswählen
3. **Secret hinzufügen**:
   - Gehe zu **Settings** → **Secrets**
   - Füge `MISTRAL_API_KEY` mit deinem [Mistral API-Key](https://console.mistral.ai/) hinzu
4. **Deployen**: Der Space wird automatisch deployt

### Lokale Entwicklung

1. **Repository klonen**:
   ```bash
   git clone https://github.com/makroskopie/Oulipian_Machine.git
   cd Oulipian_Machine
   ```

2. **Umgebung einrichten**:
   ```bash
   # Python 3.13 empfohlen
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   # .venv\Scripts\activate  # Windows
   ```

3. **Abhängigkeiten installieren**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Umgebungsvariablen setzen**:
   ```bash
   # Kopiere die Beispiel-Datei
   cp .env.example .env
   
   # Bearbeite .env und füge deinen API-Key ein
   nano .env  # oder mit einem anderen Editor
   ```

5. **App starten**:
   ```bash
   python app.py
   ```

6. **Im Browser öffnen**: [http://localhost:7860](http://localhost:7860)

---

## 🛠️ Entwicklung

### Tests ausführen

```bash
# Alle Tests
python -m pytest tests/

# Mit detaillierter Ausgabe
python -m pytest tests/ -v

# Nur bestimmte Tests
python -m pytest tests/test_constraints.py
```

### Code-Qualität

```bash
# Linting (falls installiert)
pylint app.py

# Formatierung (falls installiert)
black app.py
isort app.py
```

---

## 📦 Abhängigkeiten

- **Python**: 3.13+
- **Gradio**: 4.0.0+
- **Requests**: 2.31.0+
- **python-dotenv**: 1.0.0+
- **pytest**: 7.0.0+ (für Tests)

---

## 🤝 Beitrag leisten

1. **Fork** das Repository
2. **Branch erstellen**: `git checkout -b feature/neues-feature`
3. **Änderungen commiten**: `git commit -m "Füge neues Feature hinzu"`
4. **Pushen**: `git push origin feature/neues-feature`
5. **Pull Request erstellen**

---

## 📄 Lizenz

Dieses Projekt ist **Open Source** und kann frei verwendet, modifiziert und verteilt werden.

---

## 🙏 Dank

- [Oulipo-Gruppe](https://de.wikipedia.org/wiki/Oulipo) für die Inspiration
- [Mistral AI](https://mistral.ai/) für die KI-API
- [Gradio](https://gradio.app/) für das einfache UI-Framework
- [Hugging Face](https://huggingface.co/) für das Hosting

---

## 📞 Kontakt

Bei Fragen oder Anregungen:
- **GitHub Issues**: [Issues öffnen](https://github.com/makroskopie/Oulipian_Machine/issues)
- **Repository**: [Oulipian_Machine](https://github.com/makroskopie/Oulipian_Machine)
