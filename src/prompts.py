def build_prompt(resume_text, job_description):
    return f"""You are a resume analyst. Your task is to analyze the resume below SPECIFICALLY against the job description provided. The analysis must reflect the requirements of THIS job description — not a generic evaluation.

===== THIS JOB DESCRIPTION (analyze against this) =====
{job_description}
===== END JOB DESCRIPTION =====

===== RESUME =====
{resume_text}
===== END RESUME =====

CRITICAL RULES:
1. Your entire analysis must be driven by the JD above. Scores, missing items, and rewrites must reflect what THIS JD asks for.
2. Every "current" field must be EXACT verbatim text found in the resume. If not findable → remove the item.
3. Rewrites: only reframe existing content. NEVER add metrics, tools, or claims not in the resume.
   BAD: resume says "built web app" → rewrite adds "serving 50K users" (invented metric)
   GOOD: resume says "built web app" → rewrite says "Developed full-stack web application" (only reframing)
4. Highlights: only surface content LITERALLY in the resume.
5. Missing: only list things the JD explicitly requires AND are genuinely absent from the resume.
6. If a section has nothing valid → return empty array []. Never invent items.

Return ONLY a valid JSON object. No text before or after. No markdown fences.

{{
  "current_score": {{
    "overall": <0-100, must equal sum of all 5 breakdown values>,
    "breakdown": {{
      "skills_match": <0-30, skills in resume vs THIS JD's requirements>,
      "experience_relevance": <0-25, described work vs THIS JD's needs>,
      "tools_and_tech": <0-20, tools in resume vs THIS JD's tools>,
      "domain_alignment": <0-15, candidate domain vs THIS JD's domain>,
      "language_quality": <0-10, how specific and action-oriented the writing is>
    }},
    "summary": "<one honest sentence about how this resume fits THIS specific JD>"
  }},
  "rewrites": {{
    "projected_score": <overall + score_gain, max 100>,
    "score_gain": <0-15>,
    "items": [
      {{
        "section": "<Experience|Projects|Skills|Summary>",
        "current": "<exact verbatim quote from resume>",
        "rewrite": "<improved — same claim, better framing to match THIS JD, zero new facts>",
        "why": "<which specific requirement in THIS JD this addresses>",
        "impact": "high|medium|low"
      }}
    ]
  }},
  "highlights": {{
    "projected_score": <rewrites.projected_score + score_gain, max 100>,
    "score_gain": <0-12>,
    "items": [
      {{
        "what": "<exact text from resume that is buried but relevant to THIS JD>",
        "current_placement": "<where it sits now>",
        "why_it_matters": "<specific requirement in THIS JD this addresses>",
        "how_to_highlight": "<exact action: move to summary, lead section with it, etc.>"
      }}
    ]
  }},
  "missing": {{
    "projected_score": <highlights.projected_score + score_gain, max 100>,
    "score_gain": <0-15>,
    "items": [
      {{
        "missing": "<skill/requirement THIS JD asks for that is genuinely absent from resume>",
        "jd_requires": "<exact phrase from THIS JD above>",
        "priority": "critical|important|nice-to-have",
        "how_to_add": "<framing advice or 'genuinely absent — consider upskilling'>",
        "likely_has_it": <true only if resume shows adjacent/related experience>
      }}
    ]
  }},
  "final_projected_score": <same as missing.projected_score>
}}

Score calibration: fresh grad generic=20-40, entry partial match=35-55, mid-level=50-70, strong targeted=65-80, near-perfect=80-88. Never above 90.
"""