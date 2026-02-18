
# 🎭 Historical Debate Simulator

Welcome to **"The Great Conversation"**! This app simulates debates between historical figures using AI — powered by either **Google Gemini** (Cloud) or **Ollama** (Local).

## ✨ Features

- **☁️ Cloud AI + 🖥️ Local AI** — Choose between Google Gemini API or Ollama running on your machine
- **Dialectical Method** — Characters debate using Thesis → Antithesis logic across configurable rounds
- **Streaming Responses** — Text appears as if the characters are thinking and speaking in real-time
- **Deep Persona Prompts** — Enhanced prompts for local AI keep small models (Gemma 1B) perfectly in character
- **6 Historical Figures** — Napoleon, Marcus Aurelius, Socrates, Genghis Khan, Karl Marx, and Einstein
- **📚 Debate Memory (Selective Librarian)** — Every debate is saved locally; the 3 most relevant past debates are injected as context for historical continuity
- **⚖️ Bicameral Judging** — After each debate, the human votes and the AI acts as a Supreme Court Judge. Agree = Unanimous (2/2), Disagree = Draw (1/2)

## 🚀 Setup

### A sample debate transcript is included in the /debates directory to demonstrate the Historical Continuity logic.  Please delete this sample file before starting your own simulation to ensure your personal archive begins with a clean slate.

### 1. Install Requirements

```bash
pip install -r requirements.txt
```

### 2. Choose Your AI Engine

#### Option A: ☁️ Cloud AI (Google Gemini)
- Get a [Google Gemini API Key](https://aistudio.google.com/apikey)
- Enter it in the app's sidebar settings

#### Option B: 🖥️ Local AI (Ollama)
- Install [Ollama](https://ollama.com)
- Pull a model:
  ```bash
  ollama pull gemma3:1b
  ```
- Make sure Ollama is running:
  ```bash
  ollama serve
  ```

## ▶️ Running the App

```bash
streamlit run app.py
```

Then use the **sidebar** to switch between Cloud AI and Local AI.

## 🧪 Testing (Without Streamlit)

```bash
# Test with Local AI (Ollama)
python test_debate.py --local

# Test with a specific local model
python test_debate.py --local --model lev-gemma:latest

# Test with Cloud AI (Gemini)
python test_debate.py --api-key YOUR_API_KEY
```

## 📰 Today's News — Manual RAG

Since local AI doesn't have internet, you can give ALL characters current-world knowledge:

1. Open `intelligence_dossiers/today_news.txt`
2. Paste today's raw news — headlines, stories, anything
3. Save → the app injects it into every character's prompt as an "Intelligence Briefing"

Each character interprets the same news through their own lens — Napoleon sees strategy, Socrates asks questions, Marx analyzes class dynamics. 🎯

## 📚 Debate Memory — The Selective Librarian

Every completed debate is automatically saved as a `.txt` file in the `debates/` folder.

- **Naming**: `YYYY-MM-DD_Char1_vs_Char2_Topic.txt`
- **Before each debate**, the app scans past debates and selects the **3 most relevant** based on matching characters and topic keywords
- **Relevant context** is injected into every round's prompt as a `HISTORICAL CONTINUITY` block, so characters can reference or counter arguments from previous encounters

## ⚖️ Bicameral Judging System

After the debate concludes:

1. **🗳️ Human Vote** — You pick a winner via radio buttons
2. **🤖 AI Judge** — The AI analyzes the full transcript as a neutral "Supreme Court Judge" and picks a winner
3. **The 2/2 Rule**:
   - ✅ Both agree → **Unanimous Winner (2/2)**
   - 🤝 Disagree → **Match Draw (1/2)**

The verdict (including AI reasoning) is saved alongside the debate transcript.

## 📁 Project Structure

| File | Description |
|------|-------------|
| `app.py` | Main Streamlit app with UI, debate loop, and verdict system |
| `ai_backends.py` | Unified AI interface (CloudAI + LocalAI) |
| `personas.py` | Character definitions with cloud & local prompts |
| `debate_memory.py` | Selective Librarian — save, search, and retrieve past debates |
| `debates/` | Auto-created folder where all debate transcripts are stored |
| `intelligence_dossiers/` | Drop `today_news.txt` here with raw news for all characters |
| `test_debate.py` | CLI test script for both backends |
| `requirements.txt` | Python dependencies |

## 🖼️ Character Portraits (Optional)

Add portrait images to the project folder:
- `napoleon_portrait.png`
- `marcus_aurelius_portrait.png`
- `socrates_portrait.png`
- `genghis_khan_portrait.png`
- `karl_marx_portrait.png`
- `einstein_portrait.png`

## 🧠 How It Works

**Cloud AI** uses powerful Gemini models with standard persona prompts. **Local AI** uses enhanced "deep persona" prompts with explicit speech patterns, example phrases, and strict character-locking — designed to keep smaller models (like Gemma 1B) firmly in character.
