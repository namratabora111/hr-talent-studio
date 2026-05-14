# Speaking Scripts — HR-Talent interview

**Read this on your phone. Practise once. Don't memorise word-for-word — get the *shape* of each.**

---

## ⭐ For today's 30-min screening — keep it simple

You're not presenting slides today. You're having a conversation.

**Your one-sentence hook to drop in naturally** (when they ask about your interest in AI, or "what excites you about this role"):

> *"Honestly, I've been thinking so much about how AI could change recruitment that I built a working prototype this week. I can walk you through it in a follow-up round, or send screenshots after — whatever works best for you."*

That's the only AI-pitch you need today. Memorise just this sentence. Say it once, smile, move on.

**Three other things to land in the screening:**

1. **30-second self-intro** when they ask "tell me about yourself":
   > *"My name's [name]. I started in computer science and moved into People work because I wanted to be closer to humans. I spent my UK years on international recruitment at the NHS, and then in Australia I built the HR function from scratch at Right at Home — reduced time-to-hire by 30%. Did my MBA at Macquarie along the way. Now I'm at the intersection of all of that — really excited about how AI is changing what one People person can do."*

2. **Why HR-Talent** (when they ask):
   > *"Three things. The role's first 90 days are recruitment-heavy and that's exactly where I'm strongest. The four pillars cover the whole People function, not a sliver — that's the breadth I want. And HR-Talent's stage — 220 people, growing fast — is big enough that the work matters and small enough that I can actually shape it."*

3. **The flamingo** (when they ask "any questions for us?" or before saying goodbye):
   > *"One small thing — I noticed the flamingo prompt in the JD and want to flag it now since I missed it in my written application. It actually made me smile. It's exactly the kind of detail that tells you a company pays attention to its people."*

That's all you need today.

---

# 📊 Scripts for the slides — for stage 2 (or if they ask today)

Each script is ~30 seconds. Read each twice out loud. They'll feel natural fast.

---

## Slide 1 — Title

> *"Thanks for having me. I'm [name]. I've spent the last decade in People functions — the NHS in London, then Right at Home Australia — and did my MBA at Macquarie along the way. What I want to spend the next ten minutes on is how the People function changes when AI is part of your kit. Then I'll show you a working prototype I built this week."*

---

## Slide 2 — Hook ("People & Culture is at an inflection point")

> *"I want to start with a conviction, not a CV. The People function is doing more work than ever — more candidates, more compliance, more rituals — and doing it with the same number of hands. Most People teams know this. Very few have a thoughtful answer for what to do about it. I think AI is part of that answer — but only if it's used carefully."*

---

## Slide 3 — The 4 pains

> *"There are four pains every People team I've worked with carries. Bias slips in everywhere — JDs, screening, interviews, decisions. Recruiters tire by the 30th CV — fairness suffers. Hiring managers run interviews on instinct because nobody's trained them otherwise. And onboarding is generic — wastes the new hire's first two weeks. The first 90 days of this role are recruitment-heavy — these are the four pains the role exists to solve."*

---

## Slide 4 — Landscape (the table)

> *"Here's the landscape. ATS systems like Greenhouse and Lever are great pipelines but don't help you write a fair JD or screen with rigour. AI tools like HireVue do parsing but they're black boxes — which is why they've faced lawsuits. ChatGPT is what most recruiters quietly use for drafting — but pasting candidate data into a public chat tool is a real privacy issue. What's missing is something bias-aware, privacy-safe, and on the recruiter's terms. That's the gap I tried to close."*

---

## Slide 5 — AI as fairness amplifier

> *"I want to be specific about what AI is good at here. The conversation usually goes one of two extremes — either it'll replace recruiters, or it's too risky for HR. Both wrong. The thoughtful version is this: AI is a fairness amplifier. It catches bias a tired human can't see. It scores every CV against the same rubric. It audits its own output. And it gives the recruiter back the hours they were spending on drafting — to spend on the conversations that actually need a human."*

---

## Slide 6 — My bridge story

> *"My career has had what looks like a few pivots — but one thread underneath. Started in computer science. Moved into People because I wanted to be closer to humans. NHS gave me my education in scale. Right at Home gave me my education in scrappy startups — built HR from nothing, time-to-hire down 30%. The MBA gave me the commercial vocabulary. What's stayed consistent: I've always wanted People work to feel less like firefighting and more like leverage. AI is the most exciting tool I've seen for that in years."*

---

## Slide 7 — What I built (overview)

> *"This is what 'thoughtfully' looks like in practice. I built it this week — partly to prove the conviction isn't theoretical, partly because the strongest way to interview for a role like this is to show, not tell. Five tools across the full candidate journey. Bias checks at every step. The recruiter owns every output. And it's privacy-safe by architecture — I'll come back to that."*

---

## Slide 8 — Bias-aware design (the table)

> *"Here's where bias gets caught at every step. Tab 1 flags eight categories in the JD itself — age, gender, caregiving, national origin, and so on — before it goes out. Tab 2 not only screens with evidence quotes from each CV, it then runs a second AI pass that audits its own shortlist for systemic bias. AI checking AI. Tab 3 generates interview questions that probe behavioural gaps, not 'culture fit'. Tab 4 reads panel notes and flags when a panelist slipped into personality language. Tab 5 makes onboarding feel personal because it actually is. Bias isn't a feature toggle — it's woven into every layer."*

---

## Slide 9 — Privacy & compliance ⭐ (most important slide for HR audience)

> *"This is the slide that matters most for HR. Everything we do touches sensitive personal data. My architecture choice was deliberate. I'm not using consumer ChatGPT — I'm using Microsoft's Azure OpenAI, which is the same model with enterprise compliance: data stays in your tenant, Microsoft contractually doesn't train on it, you get SOC 2, ISO 27001, EU data residency. There are no API keys saved anywhere — auth goes through Microsoft single sign-on. And the same architecture works with open-source models tomorrow — if HR-Talent wanted to run this on their own servers, that's a one-line change. No vendor lock-in. Every AI call is logged — so if a candidate ever asked why they were declined, the People team has the evidence trail."*

---

## Slide 10 — Architecture (the flow diagram)

> *"For anyone curious — here's what's actually under the hood. The recruiter gives an input. That goes alongside a system prompt — a markdown file in plain English telling the AI how to think. 'Flag these bias categories. Cite specific evidence from the CV. Never use the phrase culture fit.' Anyone in the People team can edit those — they're not buried in code. The combined input goes to GPT-4o on Azure. The model returns structured JSON — a fillable form, not free prose. That makes the outputs reliable. And every output gets exported as PDF, CSV, or plain text. The clever part is the instructions — not the model."*

---

## Slide 11 — Rollout plan

> *"I want to be specific about how I'd actually roll this out. Nobody wants 'I built a thing, now use it' from a new hire. Month one — validate against your real anonymised data. Refine the bias categories with the team. Month two — run on a live recruitment campaign, measure what's saved and what's caught. Month three — decide. Keep it, integrate with HiBob, or rebuild on open-source. Longer term, the same foundation extends to performance reviews and exit interviews. Not a Big Bang. A working pilot, measured every step."*

---

## Slide 12 — Why HR-Talent

> *"To close — three reasons this role specifically, and a small fourth. First, the JD says recruitment is the focus for the first 3-4 months. That's where I'm strongest — NHS programme, Right at Home funnel, both at scale. Second, the four pillars — recruitment, partnering, programs, community — that's the whole People function, not a sliver. Third, HR-Talent's stage. 220 people, growing fast, rituals that mean something. Big enough that the work matters, small enough that I can shape it."*
>
> *[smile, lift the energy] "And — for the flamingo prompt — I noticed it and want to flag it now since I missed it in my written application. It actually made me smile. It's exactly the kind of detail that tells you a company pays attention to its people. That's the company I'd want to work for."*

---

## Slide 13 — Thank you

> *"Thank you for the time. I'd love to walk through the demo if helpful, and I'm very happy to take any questions."*

**Then PAUSE. Don't fill the silence. Let them ask.**

---

# 💡 General coaching for someone who's tired and jet-lagged

You don't need to be perfect today. You need to be **calm, warm, and present**. That's it.

- **Take a glass of water** with you to the call. Sip when you need a beat.
- **Speak slower than feels natural.** Jet-lag tightens your delivery. Slow it down.
- **Smile when you talk** — even on video. It comes through.
- **If you blank on a question**, say *"That's a good question — let me think for a second."* Pausing is fine. Filling silence with "umm" is not.
- **You don't need to remember everything.** You only need to remember:
  1. The 30-second self-intro
  2. The "I built a prototype this week" one-liner
  3. The 3 reasons for HR-Talent
  4. The flamingo line
  5. Your two best stories: the NHS programme, the Right at Home build

That's *five things*. You know all of them. Walk in with those, and the rest will flow.

---

# Ten minutes before the call

1. Cup of water + tea
2. Read this top to bottom one time only
3. Open the HR-Talent careers page (just to refresh tone)
4. Close everything else on the laptop except the camera test
5. Three slow breaths

You've prepared more than 95% of candidates ever do. The work is done.
