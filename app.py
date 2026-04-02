import streamlit as st
import json
import re
from dotenv import load_dotenv
load_dotenv()

from src.parser import extract_text_from_pdf
from src.prompts import build_prompt
from src.analyzer import analyze_resume

st.set_page_config(page_title="Resume Analyzer", page_icon="📄", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family:'Inter',sans-serif; background:#0d0f1a; color:#e2e8f0; }

section[data-testid="stSidebar"] { background:#111320; border-right:1px solid #1e2235; }

/* Score displays */
.score-card { background:#161825; border:1px solid #22273d; border-radius:14px; padding:20px; text-align:center; }
.score-num  { font-size:3.5rem; font-weight:800; line-height:1; }
.score-green  { color:#22c55e; }
.score-yellow { color:#eab308; }
.score-red    { color:#ef4444; }
.mini-box { background:#161825; border:1px solid #22273d; border-radius:14px; padding:16px 12px; text-align:center; }
.mini-num { font-size:2.4rem; font-weight:800; line-height:1; }
.gain-tag { display:inline-block; margin-top:5px; padding:2px 9px; border-radius:20px; font-size:.72rem; font-weight:700;
            background:rgba(34,197,94,.12); color:#22c55e; border:1px solid rgba(34,197,94,.25); }

/* Layout */
.section-box { background:#161825; border:1px solid #22273d; border-radius:14px; padding:20px 24px; margin-bottom:18px; }
.sec-label   { font-size:.68rem; font-weight:700; letter-spacing:.07em; text-transform:uppercase; color:#475569; margin-bottom:3px; }
.divider     { border:none; border-top:1px solid #1e2235; margin:22px 0; }

/* Breakdown bars */
.brow { display:flex; justify-content:space-between; align-items:center; padding:6px 0;
        border-bottom:1px solid #1a1d2e; font-size:.86rem; }
.brow:last-child { border-bottom:none; }

/* Before/After comparison cards */
.ba-wrap { display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-bottom:12px; }
.ba-card { background:#0f111e; border:1px solid #1e2235; border-radius:12px; padding:14px 16px; }
.ba-before { border-top:3px solid #ef4444; }
.ba-after  { border-top:3px solid #22c55e; }
.ba-label  { font-size:.68rem; font-weight:700; text-transform:uppercase; letter-spacing:.05em; margin-bottom:8px; }
.ba-before .ba-label { color:#ef4444; }
.ba-after  .ba-label { color:#22c55e; }
.ba-text   { font-size:.86rem; color:#e2e8f0; line-height:1.55; }
.ba-why    { font-size:.78rem; color:#64748b; margin-top:10px; border-top:1px solid #1e2235; padding-top:8px; }
.ba-section { font-size:.72rem; color:#475569; margin-top:4px; }

.impact-high   { color:#ef4444; font-size:.7rem; font-weight:700; }
.impact-medium { color:#eab308; font-size:.7rem; font-weight:700; }
.impact-low    { color:#475569; font-size:.7rem; font-weight:700; }

/* Highlight cards */
.hl-card { background:#0f111e; border:1px solid #1e2235; border-left:3px solid #f59e0b;
           border-radius:0 12px 12px 0; padding:14px 16px; margin-bottom:10px; }
/* Missing cards */
.ms-card { background:#0f111e; border:1px solid #1e2235; border-left:3px solid #8b5cf6;
           border-radius:0 12px 12px 0; padding:14px 16px; margin-bottom:10px; }

/* JD input cards */
.jd-input-card { background:#161825; border:1px solid #22273d; border-radius:14px;
                 padding:18px 20px; margin-bottom:14px; }
.jd-header { display:flex; align-items:center; justify-content:space-between; margin-bottom:0; }

/* Overview comparison */
.ov-card { background:#161825; border:1px solid #22273d; border-radius:12px; padding:14px; text-align:center; }

/* Final banner */
.final-banner { background:linear-gradient(135deg,#0f1f40,#161825); border:1px solid #3b82f6;
                border-radius:16px; padding:28px; text-align:center; margin-top:8px; }

/* JD preview box */
.jd-preview { background:#0f111e; border:1px solid #1e2235; border-radius:10px;
              padding:14px 16px; font-size:.82rem; color:#94a3b8; line-height:1.65;
              max-height:220px; overflow-y:auto; white-space:pre-wrap; word-break:break-word; }

div[data-testid="stSidebarNav"] { display:none; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def score_class(s):
    return "score-green" if s >= 70 else "score-yellow" if s >= 50 else "score-red"

def parse_json(raw):
    try:
        return json.loads(raw)
    except Exception:
        m = re.search(r'\{[\s\S]*\}', raw)
        if m:
            try:
                return json.loads(m.group())
            except Exception:
                pass
    return None

def brow_html(label, val, max_val):
    pct = int((val / max_val) * 100) if max_val else 0
    col = "#22c55e" if pct >= 70 else "#eab308" if pct >= 50 else "#ef4444"
    return f"""<div class="brow">
        <span style="color:#cbd5e1;">{label}</span>
        <div style="display:flex;align-items:center;gap:10px;">
            <div style="width:80px;height:5px;background:#1e2235;border-radius:4px;overflow:hidden;">
                <div style="width:{pct}%;height:100%;background:{col};border-radius:4px;"></div>
            </div>
            <span style="color:{col};font-weight:700;min-width:36px;text-align:right;">{val}/{max_val}</span>
        </div>
    </div>"""

def priority_badge(p):
    m = {"critical": ("#ef4444","🔴 CRITICAL"), "important": ("#eab308","🟡 IMPORTANT"), "nice-to-have": ("#475569","⚪ NICE")}
    c, l = m.get(p, ("#475569","⚪ NICE"))
    return f'<span style="color:{c};font-weight:700;font-size:.7rem;">{l}</span>'

def render_analysis(d, jd_text=""):
    cur       = d.get("current_score", {})
    rew       = d.get("rewrites", {})
    hig       = d.get("highlights", {})
    mis       = d.get("missing", {})
    overall   = cur.get("overall", 0)
    rew_score = rew.get("projected_score", overall)
    rew_gain  = rew.get("score_gain", 0)
    hig_score = hig.get("projected_score", rew_score)
    hig_gain  = hig.get("score_gain", 0)
    mis_score = mis.get("projected_score", hig_score)
    mis_gain  = mis.get("score_gain", 0)
    final     = d.get("final_projected_score", mis_score)
    rew_items = rew.get("items", [])
    hig_items = hig.get("items", [])
    mis_items = mis.get("items", [])

    # ── Two-column layout: analysis LEFT, JD reference RIGHT ─────────────────
    main_col, jd_col = st.columns([3, 1], gap="large")

    with jd_col:
        # Fixed JD sidebar showing current vs projected score + JD text
        sc = score_class(overall)
        f_sc = score_class(final)
        st.markdown(f"""<div class="section-box" style="position:sticky;top:0;">
            <div class="sec-label">Current Score</div>
            <div class="score-num {sc}" style="font-size:2.5rem;margin:6px 0;">{overall}</div>
            <div style="height:1px;background:#1e2235;margin:10px 0;"></div>
            <div class="sec-label">Projected After All Fixes</div>
            <div class="score-num {f_sc}" style="font-size:2.5rem;margin:6px 0;">{final}</div>
            <div style="color:#22c55e;font-size:.78rem;font-weight:700;margin-top:2px;">+{final - overall} pts total</div>
        </div>""", unsafe_allow_html=True)

        if jd_text:
            st.markdown('<div class="sec-label" style="margin-top:14px;margin-bottom:6px;">Job Description</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="jd-preview">{jd_text[:1500]}{"…" if len(jd_text) > 1500 else ""}</div>', unsafe_allow_html=True)

    with main_col:
        # ── Score breakdown ───────────────────────────────────────────────────
        st.markdown("#### 📊 Current Match Score")
        st.markdown(f'<p style="color:#64748b;font-size:.84rem;margin-bottom:12px;">{cur.get("summary","")}</p>', unsafe_allow_html=True)

        bd = cur.get("breakdown", {})
        rows = (
            brow_html("🛠️ Skills Match",         bd.get("skills_match", 0),         30) +
            brow_html("💼 Experience Relevance",  bd.get("experience_relevance", 0),  25) +
            brow_html("⚙️ Tools & Tech",          bd.get("tools_and_tech", 0),        20) +
            brow_html("🎯 Domain Alignment",       bd.get("domain_alignment", 0),      15) +
            brow_html("✍️ Language Quality",       bd.get("language_quality", 0),      10)
        )
        st.markdown(f'<div class="section-box">{rows}</div>', unsafe_allow_html=True)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # ── Rewrites: side-by-side before/after ──────────────────────────────
        if rew_items:
            # Score badge inline with heading
            h1, h2 = st.columns([3, 1])
            with h1:
                st.markdown("#### ✏️ What to Rewrite")
                st.markdown('<p style="color:#64748b;font-size:.84rem;margin-bottom:14px;">Weak or vague lines reframed to match this JD — using only what\'s in your resume.</p>', unsafe_allow_html=True)
            with h2:
                rsc = score_class(rew_score)
                st.markdown(f"""<div class="mini-box" style="margin-top:6px;">
                    <div class="sec-label">After rewrites</div>
                    <div class="mini-num {rsc}" style="margin:6px 0;">{rew_score}</div>
                    <div class="gain-tag">+{rew_gain} pts</div>
                </div>""", unsafe_allow_html=True)

            for item in rew_items:
                sec    = item.get("section", "")
                impact = item.get("impact", "medium")
                cur_t  = item.get("current", "")
                rew_t  = item.get("rewrite", "")
                why    = item.get("why", "")
                imp_c  = {"high": "#ef4444", "medium": "#eab308", "low": "#475569"}.get(impact, "#475569")
                imp_l  = {"high": "HIGH", "medium": "MEDIUM", "low": "LOW"}.get(impact, "LOW")

                st.markdown(f"""<div class="ba-wrap">
                    <div class="ba-card ba-before">
                        <div class="ba-label">BEFORE</div>
                        <div class="ba-text">"{cur_t}"</div>
                        <div class="ba-section">{sec}</div>
                    </div>
                    <div class="ba-card ba-after">
                        <div class="ba-label">AFTER</div>
                        <div class="ba-text">"{rew_t}"</div>
                        <div class="ba-why">
                            <span style="color:{imp_c};font-weight:700;font-size:.7rem;">● {imp_l} IMPACT</span>
                            &nbsp;·&nbsp; {why}
                        </div>
                    </div>
                </div>""", unsafe_allow_html=True)

            st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # ── Highlights ────────────────────────────────────────────────────────
        if hig_items:
            h1, h2 = st.columns([3, 1])
            with h1:
                st.markdown("#### ⭐ What to Highlight")
                st.markdown('<p style="color:#64748b;font-size:.84rem;margin-bottom:14px;">Already in your resume but buried. Surfacing these helps for this specific JD.</p>', unsafe_allow_html=True)
            with h2:
                hsc = score_class(hig_score)
                st.markdown(f"""<div class="mini-box" style="margin-top:6px;">
                    <div class="sec-label">After highlights</div>
                    <div class="mini-num {hsc}" style="margin:6px 0;">{hig_score}</div>
                    <div class="gain-tag">+{hig_gain} pts</div>
                </div>""", unsafe_allow_html=True)

            for item in hig_items:
                what  = item.get("what", "")
                place = item.get("current_placement", "")
                why   = item.get("why_it_matters", "")
                act   = item.get("how_to_highlight", "")
                st.markdown(f"""<div class="hl-card">
                    <div style="font-weight:700;font-size:.92rem;margin-bottom:8px;">⭐ {what}</div>
                    <div style="font-size:.82rem;color:#94a3b8;margin-bottom:4px;"><span style="color:#475569;font-weight:600;">Currently at:</span> {place}</div>
                    <div style="font-size:.82rem;color:#fbbf24;margin-bottom:4px;"><span style="color:#475569;font-weight:600;">Why it matters:</span> {why}</div>
                    <div style="font-size:.82rem;color:#e2e8f0;"><span style="color:#475569;font-weight:600;">→ Action:</span> {act}</div>
                </div>""", unsafe_allow_html=True)

            st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # ── Missing ───────────────────────────────────────────────────────────
        if mis_items:
            h1, h2 = st.columns([3, 1])
            with h1:
                st.markdown("#### ➕ What's Missing")
                st.markdown('<p style="color:#64748b;font-size:.84rem;margin-bottom:14px;">Genuine gaps between your resume and this JD — no guesswork, only real absences.</p>', unsafe_allow_html=True)
            with h2:
                msc = score_class(mis_score)
                st.markdown(f"""<div class="mini-box" style="margin-top:6px;">
                    <div class="sec-label">After adding</div>
                    <div class="mini-num {msc}" style="margin:6px 0;">{mis_score}</div>
                    <div class="gain-tag">+{mis_gain} pts</div>
                </div>""", unsafe_allow_html=True)

            order = {"critical": 0, "important": 1, "nice-to-have": 2}
            for item in sorted(mis_items, key=lambda x: order.get(x.get("priority", "nice-to-have"), 2)):
                missing = item.get("missing", "")
                jd_req  = item.get("jd_requires", "")
                pri     = item.get("priority", "nice-to-have")
                how     = item.get("how_to_add", "")
                likely  = item.get("likely_has_it", False)
                likely_html = '<span style="color:#22c55e;font-size:.7rem;font-weight:600;"> ✓ You likely have this</span>' if likely else ""
                st.markdown(f"""<div class="ms-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                        <div style="font-weight:700;font-size:.92rem;">{missing}{likely_html}</div>
                        {priority_badge(pri)}
                    </div>
                    <div style="font-size:.82rem;color:#94a3b8;margin-bottom:4px;"><span style="color:#475569;font-weight:600;">JD requires:</span> {jd_req}</div>
                    <div style="font-size:.82rem;color:#c4b5fd;"><span style="color:#475569;font-weight:600;">→ How to add:</span> {how}</div>
                </div>""", unsafe_allow_html=True)

            st.markdown('<hr class="divider">', unsafe_allow_html=True)

        # ── Final projected score ─────────────────────────────────────────────
        sc_f = score_class(final)
        gain = final - overall
        g_c  = "#22c55e" if gain > 0 else "#475569"
        st.markdown(f"""<div class="final-banner">
            <div style="font-size:.78rem;font-weight:600;color:#60a5fa;margin-bottom:10px;letter-spacing:.04em;">
                🎯 PROJECTED SCORE — IF ALL SUGGESTIONS ARE APPLIED
            </div>
            <div class="score-num {sc_f}" style="font-size:4.2rem;margin:8px 0;">{final}</div>
            <div style="color:#475569;font-size:.83rem;">out of 100</div>
            <div style="color:{g_c};font-weight:700;font-size:.9rem;margin-top:10px;">
                +{gain} points from your current score of {overall}
            </div>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
if "jds" not in st.session_state:
    st.session_state.jds = [{"company": "", "jd_text": ""}]
if "results" not in st.session_state:
    st.session_state.results = []


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### 📄 Resume Analyzer")
    st.markdown('<hr style="border-color:#1e2235;margin:10px 0;">', unsafe_allow_html=True)

    uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
    if uploaded_file:
        st.markdown(f'<div style="font-size:.8rem;color:#22c55e;margin-top:2px;">✓ {uploaded_file.name}</div>', unsafe_allow_html=True)

    if st.session_state.results:
        st.markdown('<hr style="border-color:#1e2235;margin:14px 0;">', unsafe_allow_html=True)
        if st.button("⬅️ New Analysis", use_container_width=True):
            st.session_state.results = []
            st.rerun()

    st.markdown('<hr style="border-color:#1e2235;margin:14px 0;">', unsafe_allow_html=True)
    st.markdown("""<div style="font-size:.76rem;color:#475569;line-height:1.9;">
        <strong style="color:#64748b;">How scores work</strong><br>
        📊 <b>Current</b> — resume as-is today<br>
        ✏️ <b>After rewrites</b> — language improved<br>
        ⭐ <b>After highlights</b> — buried content surfaced<br>
        ➕ <b>After missing added</b> — gaps closed<br><br>
        Each score is <em>conditional</em> and <em>cumulative</em>.
    </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MAIN — INPUT PAGE (no results yet)
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.results:
    st.markdown("""
    <h1 style="font-size:1.85rem;font-weight:800;margin-bottom:4px;">Resume Analyzer</h1>
    <p style="color:#64748b;font-size:.9rem;margin-bottom:0;">
        Add job descriptions below. Your resume will be analyzed against each one separately.
    </p>""", unsafe_allow_html=True)
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ── JD Cards ──────────────────────────────────────────────────────────────
    to_remove = None
    for i, jd in enumerate(st.session_state.jds):
        label = jd["company"].strip() or f"Job {i + 1}"

        with st.expander(f"📋 {label}", expanded=(i == 0)):
            row1, row2 = st.columns([4, 1])
            with row1:
                jd["company"] = st.text_input(
                    "Company / Role",
                    value=jd["company"],
                    key=f"co_{i}",
                    placeholder="e.g. Google — Software Engineer L4"
                )
            with row2:
                st.markdown("<br>", unsafe_allow_html=True)
                if len(st.session_state.jds) > 1:
                    if st.button("✕ Remove", key=f"rm_{i}"):
                        to_remove = i

            jd["jd_text"] = st.text_area(
                "Job Description",
                value=jd["jd_text"],
                height=200,
                key=f"jd_{i}",
                placeholder="Paste the full job description here…"
            )

            if jd["jd_text"].strip():
                word_count = len(jd["jd_text"].split())
                st.markdown(f'<div style="font-size:.74rem;color:#475569;margin-top:-8px;">{word_count} words</div>', unsafe_allow_html=True)

    if to_remove is not None:
        st.session_state.jds.pop(to_remove)
        st.rerun()

    # ── Action buttons ────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    b1, b2, _ = st.columns([1, 1, 2])
    with b1:
        if st.button("➕ Add Another JD", use_container_width=True):
            st.session_state.jds.append({"company": "", "jd_text": ""})
            st.rerun()
    with b2:
        analyze = st.button("🔍 Analyze All", type="primary", use_container_width=True)

    if analyze:
        if not uploaded_file:
            st.error("⬅️ Please upload your resume PDF in the sidebar first.")
        else:
            valid_jds = [jd for jd in st.session_state.jds if jd["jd_text"].strip()]
            if not valid_jds:
                st.error("Please fill in at least one Job Description.")
            else:
                resume_text = extract_text_from_pdf(uploaded_file)
                if not resume_text.strip():
                    st.error("Could not extract text from the PDF. Make sure it's a text-based PDF (not a scanned image).")
                else:
                    results    = []
                    prog       = st.progress(0, text="Starting…")

                    for idx, jd in enumerate(valid_jds):
                        label = jd["company"].strip() or f"JD {idx + 1}"
                        prog.progress(idx / len(valid_jds), text=f"Analyzing {label}…")
                        try:
                            prompt = build_prompt(resume_text, jd["jd_text"])
                            raw    = analyze_resume(prompt)
                            data   = parse_json(raw)
                            results.append({
                                "company": label,
                                "jd_text": jd["jd_text"],
                                "data":    data,
                                "raw":     raw if not data else None
                            })
                        except Exception as e:
                            results.append({
                                "company": label,
                                "jd_text": jd["jd_text"],
                                "data":    None,
                                "raw":     str(e)
                            })

                    prog.progress(1.0, text="Done!")
                    st.session_state.results = results
                    st.rerun()

    # ── Empty state ───────────────────────────────────────────────────────────
    if not any(jd["jd_text"].strip() for jd in st.session_state.jds):
        st.markdown("""<div style="text-align:center;padding:40px 20px;color:#475569;">
            <div style="font-size:2.5rem;margin-bottom:12px;">📄</div>
            <p style="font-size:.9rem;max-width:420px;margin:0 auto;line-height:1.7;">
                Open a job description above, paste the JD text, then click <strong>Analyze All</strong>.
                Add multiple JDs to compare your resume across different roles simultaneously.
            </p>
            <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:20px;">
                <div style="background:#161825;border:1px solid #22273d;border-radius:9px;padding:10px 16px;font-size:.8rem;color:#94a3b8;">📊 Current Score</div>
                <div style="background:#161825;border:1px solid #22273d;border-radius:9px;padding:10px 16px;font-size:.8rem;color:#94a3b8;">✏️ Before → After Rewrites</div>
                <div style="background:#161825;border:1px solid #22273d;border-radius:9px;padding:10px 16px;font-size:.8rem;color:#94a3b8;">⭐ What to Highlight</div>
                <div style="background:#161825;border:1px solid #22273d;border-radius:9px;padding:10px 16px;font-size:.8rem;color:#94a3b8;">➕ What's Missing</div>
            </div>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MAIN — RESULTS PAGE
# ══════════════════════════════════════════════════════════════════════════════
else:
    results = st.session_state.results

    st.markdown("""
    <h1 style="font-size:1.85rem;font-weight:800;margin-bottom:4px;">Analysis Results</h1>
    <p style="color:#64748b;font-size:.9rem;margin-bottom:0;">Your resume analyzed against each job description.</p>
    """, unsafe_allow_html=True)
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ── Overview comparison (only if multiple JDs) ────────────────────────────
    if len(results) > 1:
        st.markdown("##### 📋 Score Overview")
        cols = st.columns(len(results))
        for col, r in zip(cols, results):
            d       = r.get("data") or {}
            overall = d.get("current_score", {}).get("overall", 0) if d else 0
            final   = d.get("final_projected_score", 0) if d else 0
            sc      = score_class(overall)
            with col:
                st.markdown(f"""<div class="ov-card">
                    <div class="sec-label">{r['company']}</div>
                    <div class="score-num {sc}" style="font-size:2.2rem;margin:6px 0;">{overall}</div>
                    <div style="color:#22c55e;font-size:.75rem;font-weight:600;">→ {final} after fixes</div>
                </div>""", unsafe_allow_html=True)
        st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ── Tabs (one per JD) ─────────────────────────────────────────────────────
    tab_labels = [r["company"] for r in results]
    tabs = st.tabs(tab_labels)

    for tab, r in zip(tabs, results):
        with tab:
            if r.get("data"):
                render_analysis(r["data"], jd_text=r.get("jd_text", ""))
            else:
                st.error(f"Analysis failed for **{r['company']}**.")
                if r.get("raw"):
                    with st.expander("Show error / raw response"):
                        st.code(r["raw"], language="text")