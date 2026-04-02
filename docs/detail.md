# 📄 Comprehensive Project Detail (Internal)

## 🛠️ Technology Stack
- **Python**: Core programming language.
- **Streamlit**: Modern, high-performance UI framework for data apps.
- **Groq API**: Lightning-fast inference using the **Llama-3.3-70b-versatile** model.
- **pdfplumber**: Heavy-duty PDF text extraction (better than standard PyPDF2).
- **CSS3 / HTML5**: Custom deep-dark theme and UI components (cards, badges, score bars).

---

## 🏗️ Project Structure
- `app.py`: The heart of the application. Manages session state, handles the UI lifecycle, JD management logic, and results navigation (tabs/overview).
- `src/prompts.py`: Contains the advanced, grounded prompting logic. It enforces word-by-word grounding, anti-hallucination rules, and strict JSON output formats.
- `src/analyzer.py`: The backend connector. Configures the Groq client, handles API retries, and specifies model parameters (like the 0.4 temperature for JD-sensitive variance).
- `src/parser.py`: Simplified utility for extracting clean text from uploaded PDF resumes.
- `.env`: Stores the `GROQ_API_KEY`.
- `requirements.txt`: List of dependencies for local and cloud environments.

---

## 🧠 Core Logic & Feature Breakdown

### 1. Multi-JD Analysis
- **JD Management**: Users can add multiple job titles and descriptions via collapsible UI expanders. This prevents clutter and allows the user to focus on one JD at a time or run a batch analysis.
- **Sequential Processing**: When "Analyze All" is triggered, the system loops through each JD, sends the (Resume + Current JD) to the AI, and collects structured results for each.
- **Result Navigation**: Results are displayed in tabs, with a "Score Overview" at the top for quick comparison across all applications.

### 2. Deep Analysis (Word-by-Word Grounding)
- **Anti-Hallucination**: The prompt forces the model to read the resume first and only use verbatim quotes for its "Before" sections. It is explicitly forbidden from inventing metrics or skills the candidate hasn't listed.
- **Before vs. After Comparison**: Each rewrite item shows a side-by-side grid. The "Before" card shows the original line from the resume, and the "After" card shows the JD-optimized version.
- **JD Visibility**: On the results page, the specific Job Description is shown in a scrollable panel right next to the analysis, providing immediate context.

### 3. Conditional Cumulative Scoring
- The system calculates 4 distinct scores:
    1. **Current Score**: The "as-is" matching percentage.
    2. **After Rewrites**: Projected score gain from just language/framing fixes.
    3. **After Highlights**: Projected score gain after surfacing buried skills.
    4. **After Adding Missing**: Full potential score after closing missing gaps.
- Scores are **cumulative** and **conditional** — they only improve if the specific advice in that section is followed.

---

## 🏃 How to Run Locally

1. **Clone/Copy** all files into a folder.
2. **Setup .env**: Add your `GROQ_API_KEY`.
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the app**:
   ```bash
   streamlit run app.py
   ```

---

## ☁️ Deployment Details
- **Platform**: Streamlit Community Cloud is recommended.
- **Workflow**:
    - Push code to a private or public GitHub repo.
    - Connect GitHub to Streamlit Cloud.
    - **Crucial**: Add your `GROQ_API_KEY` to the "Secrets" section of the Streamlit dashboard as `GROQ_API_KEY="your_key"`.
