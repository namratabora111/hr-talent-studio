# HR Talent Studio — Learn + Present Deck

**Two purposes:**
1. **Learning aid** — read this 3× before tomorrow. By the third read you'll *understand* the project, not just memorise it.
2. **Presentable deck** — 13 slides, ready to assemble in PowerPoint / Google Slides if/when you need them (stage 2 onward).

**How to study it:**

- **Pass 1**: read straight through, top to bottom. Don't memorise. Just absorb.
- **Pass 2**: focus on the **"What's actually happening here"** boxes — those are the *technical truths* in plain English. If they ask you "how does it work" you draw from these.
- **Pass 3**: focus on the **"If they push"** Q&A blocks. Practise saying the answers out loud.

**Key principle for tomorrow's screening (30-min):**
Don't open the deck unless asked. Use it to *prepare*, not to *present*. Stage 1 is conversational. Stage 2 is when the deck earns its keep.

---

## Slide 1 — Hook: "The People function is at an inflection point"

### On screen

> **People & Culture is at an inflection point**
>
> 50+ CVs per role · bias hidden at every step · onboarding still feels like a checklist
>
> *Most teams know this. Few have a thoughtful answer.*

### Visual

- One bold sentence top-centre, cream background, mustard accent line below
- No bullet points. Single sentence forces them to read it.
- A tiny icon (clock or hourglass) bottom-right

### What you say (~30s)

> *"I want to start with a conviction, not a CV. The People function is doing more work than ever — more candidates, more compliance, more rituals — and it's doing it with the same number of hands. Most People teams I respect know this. Very few have a thoughtful answer for what to do about it. I think AI is part of that answer — but only if it's used carefully. That's what I want to talk about in the next ten minutes."*

### Why this slide exists

- **Hook with the problem, not yourself.** HR-Talent values "Customer-first / understand the problem before you build". Open with the customer's pain.
- This frames everything that follows. You're not "applying for a job" — you're "showing up with a point of view."

### What's actually happening here

You're using a classic consultative-selling opener: lead with the buyer's pain, position yourself as the person who's been thinking about it. This is the same opener McKinsey, Gartner, Deloitte all teach.

### If they push

- *"Strong opener. What problem specifically?"* → "I'll show you concretely on the next slide — the four problems I see, and what most current tools get wrong."

---

## Slide 2 — The 4 pains a People team carries today

### On screen

> **Four pains every People team I've worked with carries**
>
> 1. 🧾 **Bias slips in everywhere** — JDs, screening, interviews, decisions
> 2. ⏱️ **Recruiters tire by candidate 30** — drift is unavoidable, fairness suffers
> 3. 📋 **Hiring managers run unstructured interviews** — gut-feel wins, evidence loses
> 4. 🌱 **Onboarding is generic** — wastes the new hire's first two weeks

### Visual

- 2x2 grid, cream background, each quadrant with icon + headline + 1 short sentence
- No long text. Memorability first.

### What you say (~60s)

> *"There are four pains I've watched every People team carry. The first is bias — and not just in JDs, but in screening, in interview notes, in the offer-stage decision. The second is volume — when recruiters screen 50 CVs, the 30th candidate is read by a tired version of the same person who read the first. The third is interview quality — most hiring managers run interviews on instinct because they've never been trained to do otherwise. And the fourth is onboarding — the most magical moment in a new hire's relationship with you, and most companies hand them a generic checklist."*
>
> *"The first 90 days of this role are recruitment-heavy — these are the four pains the role exists to solve."*

### Why this slide exists

You name the **pains in their language** before you offer a solution. They nod through this slide because every People person has felt these.

### What's actually happening here

Each of these maps to a specific tab in your prototype:
- Bias → Tab 1 (JD) + Tab 2 (Screener bias audit) + Tab 4 (Panel bias flags)
- Volume → Tab 2 (parallel screening, 8 CVs in 20s)
- Interview quality → Tab 3 (gap-targeted questions + rubric)
- Onboarding → Tab 5 (personalised plan)

So when you walk through the demo later, you're closing the loop on this slide.

### If they push

- *"Where's your evidence for these pains?"* → "Two sources. My own experience — the NHS programme had this exact pattern, Right at Home had it harder because we had no funnel discipline at all. And the public research — SHRM, Gartner, McKinsey have all published on bias in screening, time-to-hire benchmarks, and onboarding's correlation with first-year retention."

---

## Slide 3 — What's available today, and what's missing

### On screen

> **The current landscape — and the gaps**
>
> | Solution | What it does | What's missing |
> |---|---|---|
> | **ATS (Greenhouse, Lever)** | Pipeline + workflow | No bias detection, generic comms |
> | **AI screening (HireVue, etc.)** | Resume parsing | Black box, contested fairness |
> | **ChatGPT informally** | Quick rewrites | Privacy risk, unreliable, off-brand |
> | **Generic LLM tools** | Drafts content | No HR-specific guardrails |
>
> *Nothing on this list is **bias-aware, privacy-safe, and built on the recruiter's terms.***

### Visual

- 4-row table, clear typography, italicised tagline at bottom
- Highlight the bottom row in mustard

### What you say (~75s)

> *"Here's the landscape today. ATS systems like Greenhouse and Lever are great pipelines but they don't help you write a fair JD or screen with rigour. Dedicated AI screening tools like HireVue do parsing, but they're black boxes — which is why they've faced fairness lawsuits. ChatGPT is what most recruiters quietly use for drafting — but pasting candidate data into a public chat tool is a real privacy issue. And generic LLM wrappers don't have the HR-specific guardrails to stop bias from leaking back in."*
>
> *"What I see missing is a tool that's bias-aware by design, privacy-safe by architecture, and stays on the recruiter's terms — meaning the recruiter sees and owns every output. That's the gap I tried to close."*

### Why this slide exists

This is your **competitive moat slide.** You're showing you've thought about the market, not just built a fun toy. Hiring panels love when candidates show category awareness.

### What's actually happening here — important to learn

These competitors are real:
- **Greenhouse / Lever** = applicant tracking systems (ATS). They store CVs and manage pipelines. They don't do AI screening.
- **HireVue** = AI video-interview tool. They analyse video for "fit" — controversial, faced lawsuits in NY, EU.
- **ChatGPT** = OpenAI's free/paid consumer product. People paste candidate data into it. **Major privacy issue** — that data trains the model, and is logged.
- **Generic wrappers** = startups that bolt a UI onto ChatGPT. No HR-specific bias detection, no compliance.

**Your tool is different on three axes:**
1. **HR-specific guardrails** — your prompts explicitly tell the AI which bias categories to flag (Age, Gender, Caregiving, etc.) and what evidence to cite.
2. **Privacy architecture** — uses Azure OpenAI, which is Microsoft's enterprise version. Data stays in HR-Talent's tenant. **Not** trained on. **Not** logged for OpenAI's benefit.
3. **Bias self-audit** — Tab 2 runs a *second AI pass* that audits the *first* AI's shortlist for systemic bias. AI checking AI. None of the competitors do this.

### If they push

- *"Why not just use Greenhouse's AI features?"* → "Greenhouse is great at pipelines, but their AI features are still emerging and not bias-first. My approach can be *combined* with an ATS — these aren't either/or."
- *"What about HireVue?"* → "HireVue analyses *video* for personality signals, which is what got them in trouble — algorithmic personality scoring is contested. My approach analyses *text* against *evidence-based criteria* the recruiter wrote. Different problem space."
- *"Have you actually used these tools?"* → "I've used Greenhouse and Lever as a recruiter. I've experimented with ChatGPT and Claude for drafting. I haven't used HireVue, but I've read the lawsuits and the EEOC guidance — that's why I steered clear of personality inference."

---

## Slide 4 — The opportunity: AI as a fairness amplifier

### On screen

> **AI used thoughtfully isn't a shortcut — it's a fairness amplifier**
>
> ✅ Catches bias the human is too tired to see
> ✅ Scores every CV against the **same** rubric
> ✅ Audits its own output for systemic bias
> ✅ Frees the recruiter to spend time on the human conversations
>
> *The recruiter still owns every decision. The AI does the work that doesn't need a human.*

### Visual

- Cream background, four short bullets each with a tick
- Pull-quote at bottom in mustard
- An optional "human + AI" simple icon

### What you say (~60s)

> *"I want to be specific about what AI is good at here, because the conversation often goes one of two extremes. One is 'AI is going to replace recruiters' — wrong, and not where the value is. The other is 'AI is too risky for HR' — also wrong, but understandable, because most early implementations have been clumsy."*
>
> *"The thoughtful version is this: AI is a fairness amplifier. It catches bias a tired human can't always see. It scores every CV against the *same* rubric — humans drift, models don't. It audits its own output. And critically, it gives the recruiter back the hours they were spending on drafting and screening — so they can spend more time on the parts of recruitment that actually need a human, like conversations with candidates and conversations with hiring managers."*
>
> *"That's the version I designed for."*

### Why this slide exists

Counter the "AI = replacement" anxiety **before they raise it.** Pre-empt the objection. Reframe AI as *augmenting* the recruiter, not displacing them.

### What's actually happening here

The phrase "fairness amplifier" is an inverse of the common phrase "AI bias amplifier." You're flipping the script — yes, badly designed AI can amplify bias; well-designed AI can amplify fairness.

The four bullets map to design choices in your project:
- "Catches bias the human can't see" = bias_flags in Tab 1 + Tab 4 panel notes
- "Same rubric for every CV" = consistent scorecard input to every screen_candidate call
- "Audits its own output" = Tab 2's review_shortlist_bias second pass
- "Frees the recruiter" = the time savings (parallel screening, draft emails, generated rubrics)

### If they push

- *"What if the AI itself is biased?"* → "It can be — that's why every claim in my output cites specific evidence from the CV, and a second AI pass audits the shortlist as a whole. The recruiter validates everything before it leaves the building. The AI is a colleague, not a judge."

---

## Slide 5 — My journey: the bridge

### On screen

> **From code to people, and now back together**
>
> 🎓  **CS undergrad** — engineering mindset
> 🏥  **NHS London** — international recruitment at scale
> 🏡  **Right at Home Australia** — built HR from zero
> 🎓  **MBA, Macquarie** — strategic + commercial
> 🤖  **Now** — applied AI as the natural next layer
>
> *I've always wanted People work to feel less like firefighting and more like leverage.*

### Visual

- Vertical timeline with icons, OR five small cards in a row
- Pull-quote at bottom in mustard, italicised

### What you say (~60s)

> *"My career has had what looks like a few pivots — but there's a single thread underneath. I started in computer science as an undergrad. I moved into People work because I wanted to be closer to humans. The NHS gave me my education in scale and regulation — running an international programme that became the blueprint for similar future ones. Right at Home gave me my education in scrappy startups — building HR from nothing. The MBA gave me the commercial vocabulary."*
>
> *"What's been consistent is this: I've always wanted People work to feel less like firefighting and more like leverage. Generative AI is the most exciting tool I've seen for that in years. My background lets me think about it from both sides — the technical reality and the HR reality. That's the bridge I want to build into this role."*

### Why this slide exists

Now you've earned the right to talk about yourself — *after* you've shown you understand the problem. Order matters.

### Likely they ask:

- *"How technical do you get day-to-day?"* → "I'm not an engineer. I'm a People person who can read code, ask the right questions of engineers, and prototype my own ideas when I need to test them. I built the prototype I'll show you using AI-assisted coding — which is itself part of the message: this is now possible for non-engineers."
- *"What's your favourite part of HR?"* → "Recruitment. Specifically, the moment when you've designed a fair process, run it well, and watched a candidate from an unexpected background succeed because the rubric let them be seen. That's the moment I'm chasing."

---

## Slide 6 — What I built: HR Talent Studio

### On screen

> **A working prototype — built in 3 days**
>
> **5 tools across the candidate-to-employee journey:**
>
> 1️⃣  **JD Optimiser**       Catches bias before the role goes out
> 2️⃣  **Resume Screener**     Ranks candidates with evidence + bias self-audit
> 3️⃣  **Interview Kit**       Gap-targeted questions + scoring rubric
> 4️⃣  **Hiring Decision**     Synthesises panel notes, drafts the email
> 5️⃣  **Onboarding Plan**     Buddy match + 30/60/90 + Day 1
>
> *Bias checks at every step. Recruiter owns every output. Privacy by architecture.*

### Visual

- 5 numbered tiles vertical or 5-across horizontal
- Mustard "5 tools across the journey" header
- Pull-quote at bottom in italic

### What you say (~75s)

> *"This is what 'thoughtfully' looks like in practice. I built this prototype this week — partly to prove the conviction isn't theoretical, partly because I think the strongest way to interview for a role like this is to show, not tell."*
>
> *"It walks through the full candidate journey, end to end. Five tools. Bias checks at every step. The recruiter owns every output. And it's privacy-safe by architecture — I'll come back to that in a moment."*

### Why this slide exists

This is the "transition slide" — you're moving from concept to artifact. Crucially: you mention "privacy by architecture" here as a teaser, then unpack it on slide 8.

### What's actually happening here

The structure is deliberate:
- Tabs 1-2 = pre-interview (JD + screening)
- Tab 3 = during interview prep
- Tab 4 = post-interview decision
- Tab 5 = post-hire onboarding

Each tab uses **the same architectural pattern**:
1. Inputs (JD, CV, notes)
2. A **system prompt** (a markdown file in plain English that tells the AI exactly how to think — what bias to flag, what voice to use, what evidence to cite)
3. **GPT-4o via Azure OpenAI** (Microsoft's enterprise version)
4. **Structured JSON output** (not free-form prose — fillable forms)
5. **PDF / CSV / plain-text export** for the recruiter

Knowing this structure means you can answer "how does it work" coherently.

---

## Slide 7 — Tab-by-tab: the bias-aware design

### On screen

> **Bias-aware design at every layer**
>
> | Tab | Input | What the AI does | Bias check |
> |---|---|---|---|
> | 1. JD Optimiser | Rough draft | Rewrite + structure | Flags 8 bias categories |
> | 2. Screener | JD + CVs | Score with evidence | **Self-audit** of shortlist |
> | 3. Interview Kit | Candidate gaps | Gap-targeted Qs + rubric | Anti "culture fit" by design |
> | 4. Decision | Panel notes | Synthesise + recommend | Flags panelist bias slips |
> | 5. Onboarding | Hire profile | 30/60/90 + buddy match | Personalised, not generic |

### Visual

- 5-row table with clear column headers
- Highlight Tab 2's "self-audit" cell in mustard

### What you say (~75s)

> *"Here's where bias gets caught at every step. Tab 1 flags eight categories — age, gender, caregiving, national origin, class, education, and so on — *in the JD itself*, before it goes out. Tab 2 not only screens fairly with evidence quotes from each CV, it then runs a *second* AI pass that audits its own shortlist — that's the self-audit in mustard there. Tab 3's interview questions are designed to probe specific behavioural gaps, not 'culture fit'. Tab 4 reads the panel's notes and flags when a panelist slipped into personality language instead of capability. And Tab 5 makes onboarding feel personal because it actually is — built from this candidate's specific gaps."*
>
> *"Bias isn't a feature toggle. It's woven into every layer."*

### Why this slide exists

This is the **technical-but-accessible slide.** Anyone with HR experience reads this and gets it. It also gives you cover for the technical questions — pointing back to "the bias checks are in the prompts" lets you answer without needing to be an engineer.

### What's actually happening here — important to learn

Each tab's "bias check" is implemented via the **system prompt** — a markdown file that tells the AI:
- Which bias categories to care about (e.g., "Age, Gender, Caregiving...")
- What evidence to cite (e.g., "every claim must reference a specific phrase from the CV")
- What language to avoid in its own output (e.g., "never use 'culture fit' as a reason")

The AI's output is then **structured JSON** with explicit `bias_flags` and `bias_self_check` fields — so the recruiter can see them clearly and override if needed.

The "self-audit" in Tab 2 is a separate AI call: take the *first* AI's shortlist and ask a *different* AI prompt "is this shortlist systematically biased?". Two AI passes, different roles.

### If they push

- *"How do you know the bias categories are the right ones?"* → "They're drawn from public guidance — SHRM, EEOC in the US, Fair Work Australia, the EU AI Act. The prompts are markdown files that anyone in the People team can edit — adding a category is changing one line of plain English."
- *"What if two AI passes are still biased in the same way?"* → "Possible — that's why the recruiter validates the final shortlist. The two-pass design reduces the risk; it doesn't eliminate it. The point is to surface the question, not pretend it's solved."

---

## Slide 8 — Privacy & compliance: why this design matters

### On screen

> **Privacy and compliance — by architecture, not by promise**
>
> 🔒  **Enterprise AI, not consumer ChatGPT** — Azure OpenAI tenant; data stays in HR-Talent's environment
> 🔒  **No training on company data** — Microsoft contractual guarantee
> 🔒  **No keys, no secrets** — auth via Microsoft single sign-on
> 🔒  **Open-source ready** — same architecture works with on-premise models tomorrow
> 🔒  **Auditable** — every AI call logged with timing, inputs, outputs

### Visual

- 5 lock-icon bullets, mustard accents
- A small architecture diagram bottom-right (optional)

### What you say (~90s)

> *"This is the slide that matters most for HR specifically — because everything we do touches sensitive personal data."*
>
> *"My architecture choice was deliberate. I'm not using consumer ChatGPT — I'm using Microsoft's Azure OpenAI, which is the same model with enterprise compliance: data stays in your tenant, Microsoft contractually guarantees they don't train on it, you get SOC 2, ISO 27001, EU data residency. That's a different category of tool from pasting CVs into ChatGPT."*
>
> *"There are no API keys saved on this laptop. Authentication goes through Microsoft single sign-on — when the laptop is logged into the company, the app is logged in. When it's not, it's not."*
>
> *"And critically — the same architecture works with open-source models tomorrow. If HR-Talent wanted to run this on Llama or Mistral on their own servers, that's a one-line change in the code. No vendor lock-in. That matters because the AI landscape is moving fast — what's optimal today may not be in 18 months."*
>
> *"Every AI call is logged — timestamp, input size, output, elapsed time. So if a candidate ever asked 'why was I declined?', the People team can show the evidence trail."*

### Why this slide exists

**This is the slide that wins HR audiences.** Privacy and compliance are the #1 reason People teams hesitate on AI. Address it directly, with specifics.

### What's actually happening here — critical to learn

Three concepts to know cold:

**1. Azure OpenAI vs ChatGPT**
- ChatGPT (chat.openai.com) = consumer product. Inputs MAY be used for training. Logged for OpenAI's benefit.
- Azure OpenAI = Microsoft enterprise version. Same GPT-4 model. Inputs **NOT** used for training. Stays in customer's Azure tenant. SOC 2, ISO 27001 compliant, EU data residency available.

**2. AAD (Azure Active Directory) authentication**
- Old way: API keys stored in code or env files (risky if leaked)
- This project: AAD bearer tokens via DefaultAzureCredential. The laptop's `az login` session generates short-lived tokens. No long-lived secrets.

**3. Vendor neutrality / open-source readiness**
- The project's architecture is: prompts → LLM → structured JSON
- The LLM is *one component*. Today it's GPT-4o on Azure. Tomorrow it could be:
  - Llama 3.3 (Meta, open-source, runs on-premise)
  - Mistral (French, open-source)
  - Phi-3 (Microsoft, small + open-source)
- Switching = changing one function (`get_client()` in `app/llm.py`). The prompts and the bias logic stay the same.

**Why this matters for an HR audience**: it means the value of the project isn't the model — it's the *bias-aware design* and the *prompts*. Those are durable. Models are interchangeable.

### If they push

- *"What about EU AI Act compliance?"* → "The EU AI Act has stricter rules for 'high-risk' AI systems, which includes recruitment. My design supports compliance: human-in-the-loop on every decision, audit logs, transparency on what data the AI sees. Implementing the full Act would need a formal risk assessment, but the architecture is built to support it."
- *"What if Microsoft's terms change?"* → "That's why the architecture is vendor-neutral. If Microsoft's terms or pricing change, we move to open-source models. The transition is a one-week engineering exercise, not a six-month migration."
- *"How would this handle real PII at scale?"* → "Three layers. First, Azure OpenAI's tenant isolation. Second, audit logging so you can see what was sent. Third, optional preprocessing — for very sensitive fields, you'd redact before sending. For first-line CV screening, the standard tenant model is sufficient — no different from any HR SaaS."

---

## Slide 9 — How the architecture works (in plain English)

### On screen

> **What's actually under the hood**
>
> ```
> Recruiter input  ─►  System prompt (plain English instructions)
>                  ─►  Azure OpenAI (GPT-4o)
>                  ─►  Structured JSON output
>                  ─►  PDF / CSV / plain text the recruiter shares
> ```
>
> *Every output is auditable, exportable, and editable.*

### Visual

- Simple 4-step horizontal flow diagram
- Cream + mustard, no clutter
- Italicised tagline at bottom

### What you say (~75s)

> *"For anyone curious about what's actually under the hood — here it is in plain English."*
>
> *"The recruiter gives an input — a JD, a CV, panel notes, whatever. That input goes alongside what's called a 'system prompt' — which is just a markdown file written in plain English that tells the AI how to think. Things like 'flag these eight bias categories', 'cite specific evidence from the CV', 'never use the phrase culture fit'. Anyone in the People team can edit those files — they're not buried in code."*
>
> *"The combined input goes to Azure OpenAI's GPT-4o model. The model returns a structured JSON output — meaning a fillable form, not free-form prose. That's deliberate — it makes outputs reliable and exportable."*
>
> *"And finally, every output gets converted into a format the recruiter can actually use — PDF for sharing, CSV for spreadsheets, plain text for emails. Nothing is locked in the tool."*

### Why this slide exists

You're showing you **understand what you built**, even though you used AI assistance to write it. This earns trust.

### What's actually happening here — critical to learn

**The system prompt is the secret sauce.**

A system prompt is just a paragraph of instructions to the AI, like: *"You are an HR partner reviewing JDs. Flag bias in these categories: age, gender, caregiving... For each flag, cite the original phrase, explain why, and rewrite it. Return JSON with this exact structure: ..."*

The AI then follows those instructions for every input. The prompts are in `prompts/jd_optimiser.md`, `prompts/resume_screener.md`, etc. — five files in total, each one a paragraph of plain English.

**This is why the project is portable** — the prompts are the IP. The model is interchangeable.

**Structured JSON output** — when you tell the AI "respond in this exact JSON shape", you get reliable fields (`polished_jd_markdown`, `bias_flags`, `scorecard`) that your code can render predictably. This is how you get the rendered tabs you see in the demo, instead of paragraphs of inconsistent prose.

### If they push

- *"You wrote the prompts yourself?"* → "Yes — they're plain English, not code. That's the part where my HR knowledge mattered. The prompts encode what *bias actually looks like in HR*, which is a domain question, not an engineering one."
- *"Could a non-engineer maintain this?"* → "Yes. The prompts are markdown files. A People person can edit them in any text editor. The hardest engineering bit — wiring the model into the UI — is now done."
- *"What if GPT-4o gets deprecated?"* → "Models like this are versioned. We'd test the next version side-by-side and migrate. The prompts and the bias logic don't change."

---

## Slide 10 — What I'd do if I joined: rolling this out

### On screen

> **If I joined HR-Talent — how this becomes real**
>
> **Month 1**: Validate against your real (anonymised) data, refine bias categories with the team
> **Month 2**: Run on live recruitment campaign — measure time saved, bias caught, candidate experience
> **Month 3**: Decide — keep, integrate with HiBob/your ATS, or rebuild on open-source for full data sovereignty
> **Month 6**: Extend to performance reviews, internal mobility, exit interviews
>
> *Not a Big Bang. A working pilot, measured every step.*

### Visual

- 4-step roadmap with mustard accents
- "Not a Big Bang" tagline at bottom

### What you say (~75s)

> *"I want to be specific about how I'd actually roll this out — because nobody wants 'I built a thing, now use it' from a new hire."*
>
> *"Month 1, I'd validate against your real anonymised data — does the bias detection catch what your team would catch? What does it miss? And critically, refine the bias categories with the team — what does fair recruiting look like at HR-Talent specifically?"*
>
> *"Month 2, I'd run it on a live campaign — say the next round of restaurant success manager hires — and measure: time saved per role, bias caught at each step, candidate experience scores. Real data, not vibes."*
>
> *"Month 3, decision time — does this earn its keep? If yes, we look at whether it should integrate with HiBob, whether it should be rebuilt on open-source models for full data sovereignty, or whether it stays standalone for the People team's use."*
>
> *"And longer term, the same architecture extends to performance reviews, internal mobility, even exit interviews — same bias-aware foundation, different domain."*

### Why this slide exists

**Closes the "is this a toy or could you actually use it?" loop.** Shows you've thought past the demo.

### If they push

- *"What if the team doesn't want AI in their workflow?"* → "Then we don't push it. The first month is about *validating* — listening to the team, not selling. If their feedback is 'we don't want this', the project stays at concept."
- *"Who pays for the AI usage?"* → "Azure OpenAI usage is genuinely small — for this volume, single-digit dollars per month. The cost is dwarfed by the time savings. I'd run a 90-day pilot at minimal spend and measure."

---

## Slide 11 — Why this role at HR-Talent specifically

### On screen

> **Why HR-Talent, why this role**
>
> 🎯  **Recruitment-heavy first 90 days** — exactly where I'm strongest
> 🤝  **All four pillars match my interest** — not just hiring; partnering, programs, community
> 🚀  **Right scale** — 220 people, growing fast, room to actually shape things
> 🦩  **Flamingo** — *(I noticed the prompt and want to flag it now since it wasn't in my written.)*
>
> *I'd love to bring this energy and this toolkit to a team that genuinely values ownership and momentum.*

### Visual

- 4 bullets, cream + mustard
- The flamingo line in smaller text, gentle smile-worthy

### What you say (~60s)

> *"To close — three reasons this role specifically, and a small fourth."*
>
> *"First, the JD says recruitment is the focus for the first 3-4 months. That's where I do my best work — it's the part of HR I genuinely love, and I have evidence: NHS international programme, Right at Home from-scratch funnel."*
>
> *"Second, the four pillars — recruitment, partnering, internal programs, office community — that's the *whole* People function, not a sliver. That's the breadth I want."*
>
> *"Third, HR-Talent's stage. 220 people, growing fast, rituals that mean something. Big enough that the work matters, small enough that I can shape it."*
>
> *"\[smile\] And the flamingo — I want to flag it now since I missed it in my written application. It actually made me smile. It's exactly the kind of detail that tells you a company pays attention to its people. That's the company I'd want to work for."*

### Why this slide exists

The closer. Three substantive reasons + one charming detail. The flamingo line lands the "attention to detail + sense of humour" signal in 10 words.

---

## Slide 12 — Thank you / let's talk

### On screen

> **Thank you**
>
> *Excited to walk through the demo, and to take any questions.*
>
> 📩  \[your email\]
> 🔗  \[LinkedIn\]

### Visual

- Restrained, generous whitespace
- Small icon line at bottom for contact

### What you say (~15s)

> *"Thank you for the time. I'd love to walk through the demo if helpful, and I'm very happy to take any questions."*

---

## Slide 13 (appendix) — Q&A you should have crisp answers for

This isn't a slide for the deck — it's your **homework**. Read these answers out loud until you can deliver them naturally.

### Q1 — "How does it actually work?"

> *"At a high level: the recruiter gives an input — a JD or CVs. That goes alongside instructions in plain English — what bias to flag, what evidence to cite. The AI returns a structured response — JSON, basically a filled-in form — which I render into the tabs you see. The recruiter validates and exports. The clever part is the instructions, not the model — those instructions are markdown files anyone in the People team can edit."*

### Q2 — "Isn't this just ChatGPT in a box?"

> *"The model underneath is similar, yes. But ChatGPT alone gives you long paragraphs you can't trust. The work here is in the structure — telling the AI exactly what evidence to cite, what bias to flag, what voice to use. The AI is the engine. The recipe is the value. And critically, this runs on Azure OpenAI — Microsoft's enterprise tier — so company data stays in the tenant, doesn't go to OpenAI for training. ChatGPT does the opposite."*

### Q3 — "Are you replacing recruiters?"

> *"No, the opposite. The recruiter still owns every decision. The AI removes the 30 minutes of writing the JD, the 4 hours of screening 50 CVs, the 20 minutes of drafting offer emails. That's 6 hours per role given back — to spend on the parts that need a human, like the candidate conversation."*

### Q4 — "What about hallucinations?"

> *"Two safeguards. First, every claim has to cite specific evidence from the CV — quotes, not paraphrases. If the AI says 'Sarah has strong negotiation experience', it has to back that with a phrase from the CV. Second, a separate AI pass audits the shortlist for systemic bias — AI checking AI. The recruiter validates everything before it leaves the building."*

### Q5 — "What's the cost?"

> *"For the volume HR-Talent would generate — single-digit dollars per month on Azure OpenAI usage. The cost is genuinely trivial compared to time saved. I'd run a 90-day pilot with minimal spend and measure ROI."*

### Q6 — "Could we use this with our ATS like Greenhouse or HiBob?"

> *"Yes — these are not either/or. The Talent Studio is five micro-services, each one driving one pillar. They could plug into your ATS via API. What I have today is the proof that the prompts and the bias checks work; integration is the next layer once we know which ATS you'd want to integrate with."*

### Q7 — "How do you know the AI is fair?"

> *"You don't trust it on faith — you measure. In the demo I'll show you how each output cites specific evidence. In a real rollout, you'd compare AI shortlists against panel-only shortlists and look for divergence. Where they diverge, you investigate. That's the same process you'd use to evaluate any new screening tool."*

### Q8 — "What if your prompts have bias baked in?"

> *"Possible — that's why the prompts are markdown files anyone can read and edit, not hidden in code. A new bias category gets added by changing one line of plain English. The prompts are reviewable artifacts, not opaque models."*

### Q9 — "Have you tested this with real candidates?"

> *"No — this is a prototype built on synthetic data for the conversation today. The data is realistic but fictional. Real validation is something I'd do in month 1 if I joined."*

### Q10 — "What if I'm not technical and need to maintain this?"

> *"You'd need an engineer to keep the platform running — that's true of any tool. But the *content* — the bias categories, the HR-Talent voice, the rubric criteria — is in plain English files. The People team owns the content; engineering keeps the lights on."*

### Q11 — "What about EU AI Act / Australian compliance?"

> *"The EU AI Act classifies recruitment AI as high-risk, with rules around transparency, human-in-the-loop, and audit trails. My design supports those requirements: every output is auditable, the recruiter validates every decision, the prompts are reviewable. Full compliance would need a formal risk assessment, but the architecture is built for it. Australia is generally less prescriptive but the principles map."*

### Q12 — "What's the biggest weakness of this approach?"

> *"Two. First, prompt sensitivity — the quality depends on how well the prompts are written. They need ongoing care. Second, edge cases — for non-standard CVs (creative roles, returners, atypical career paths), the AI's judgment may need extra human review. I'd flag these as the two real maintenance items."*

---

## Glossary — terms to know cold

**LLM (Large Language Model)** — the AI model that generates text. GPT-4, Claude, Llama are LLMs.

**GPT-4 / GPT-4o** — OpenAI's flagship model. "o" = "omni" (handles text, image, audio). What we use here.

**Azure OpenAI** — Microsoft's enterprise wrapper around OpenAI's models. Adds compliance, data residency, customer-tenant isolation. **NOT** the same as ChatGPT.

**API (Application Programming Interface)** — how one piece of software talks to another. We call the Azure OpenAI API to get model responses.

**System prompt** — the "instructions" we give to the AI before each task. Plain English, lives in markdown files in `prompts/`.

**Structured output (JSON)** — when we tell the AI "respond in this exact format", we get a filled-in form instead of free prose. Makes outputs reliable.

**Prompt engineering** — the practice of writing good system prompts. This is the skill that matters for AI tools — more than coding ability.

**Token** — a chunk of text the model processes. Roughly 1 token = 0.75 words. Pricing is per token.

**RAG (Retrieval-Augmented Generation)** — a pattern where the AI looks up relevant documents before answering. We don't use it here, but you may hear it.

**Fine-tuning** — training a model on specific data. Expensive, often unnecessary. Prompt engineering usually beats fine-tuning for use cases like ours.

**Vendor lock-in** — being dependent on a specific provider. Our architecture avoids it — same prompts work on different models.

**Open-source model** — a model whose weights are publicly available (Llama, Mistral, Phi). Can run on company servers without sending data anywhere.

**On-premise / on-prem** — running software on company-owned infrastructure rather than the cloud. The strictest privacy posture.

**EU AI Act** — European law (2024) regulating AI. Recruitment AI is classified "high-risk" and has specific compliance requirements.

**SOC 2 / ISO 27001** — security and compliance certifications. Azure OpenAI has both. ChatGPT consumer doesn't apply at this level.

**SSO / AAD (Azure Active Directory)** — single sign-on. The auth method this project uses — no API keys saved.

---

## Final coaching for tomorrow

You've done good work. Three things to keep in mind:

1. **In stage 1 (30 min), don't open the deck.** Use it to *prepare*. The deck is for stage 2.
2. **You're allowed to say "I used AI to help me build this".** It's not cheating — it's literally the thing you're pitching. *"I built this with AI assistance — which is itself part of the message: this is now possible for non-engineers, and that's the shift that makes this an inflection point."*
3. **If they ask something deep-technical you don't know, the honest answer is the right one.** *"I'd want to bring an engineer into that conversation — but here's how I'd think about it..."* That signals self-awareness, which they want.

You're prepared. Walk in confident.
