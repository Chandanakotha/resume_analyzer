#  AI Resume & Multi-JD Analyzer

An advanced, word-by-word LinkedIn/Resume analyzer designed to compare a single resume against **multiple** Job Descriptions (JDs) simultaneously. It provides grounded, anti-hallucination analysis with cumulative score projections for each set of fixes.

---

##  Key Features

- ** Multi-JD Support**: Add multiple JDs and compare how your resume matches each role on experience, skills, tools, and domain alignment.
- ** Anti-Hallucination Prompting**: Uses a strict grounding logic that only analyzes verbatim content from your resume — no invented metrics or fake skills.
- ** Cumulative Improvement Scoring**: Shows your score as it is today, and how it increases after rewrites, highlights, and adding missing gaps.
- ** Side-by-Side Comparison**: Clear "Before" vs. "After" rewrite cards for immediate, JD-optimized improvements.
- ** Buried Skill Surfacing**: Identifies relevant skills in your resume that are underplayed and gives specific instructions to move/highlight them.
- ** Missing Gap Analysis**: Pinpoints genuinely missing requirements and suggests how to frame adjacent experience to close the gap.

---

## 🛠️ Technology Stack
- **AI Backend**: Groq API (Llama-3.3-70b-versatile)
- **UI Framework**: Streamlit (Dark Theme)
- **Document Parsing**: pdfplumber
- **Logic**: Python-driven deep-semantic analysis

---

## Project Structure

- `app.py`: Main Streamlit application and UI logic.
- `src/`: Core logic and backend modules.
  - `analyzer.py`: Handles Groq API integration and inference.
  - `prompts.py`: Strategic grounded prompting and JSON schemas.
  - `parser.py`: PDF extraction logic.
- `docs/`: In-depth documentation and technical deep-dives.
- `.env`: API configuration.
- `requirements.txt`: Python package dependencies.

---

## Quick Start

### 1. Prerequisites
- Python 3.10+
- A [Groq API Key](https://console.groq.com/keys)

### 2. Setup
1. Clone this repository:
   ```bash
   git clone https://github.com/yourusername/resume-analyzer.git
   cd resume-analyzer
   ```
2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the root directory and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

### 3. Run the App
```bash
streamlit run app.py
```

---

## Deployment instructions (Streamlit Cloud)

1. Push your code to a GitHub repository.
2. Sign in to [Streamlit Cloud](https://share.streamlit.io/).
3. Connect your GitHub account and select this repository.
4. Add your **Secrets** in the Streamlit Cloud dashboard:
   - Click "Settings" → "Secrets"
   - Paste: `GROQ_API_KEY="your_groq_api_key_here"`
5. Click **Deploy!**

---

##live app
https://ai-careerlens.streamlit.app/

##  License
This project is licensed under the MIT License - see the LICENSE file for details.
