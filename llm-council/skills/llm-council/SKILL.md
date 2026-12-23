---
name: llm-council
description: "Run any question, idea, or decision through a council of 5 AI advisors, each running as its own isolated agent, who independently analyze it, peer-review each other anonymously, and synthesize a final verdict. Based on Karpathy's LLM Council methodology. MANDATORY TRIGGERS: 'council this', 'run the council', 'war room this', 'pressure-test this', 'stress-test this', 'debate this', 'quick council', 'mixed council'. STRONG TRIGGERS (use when combined with a real decision or tradeoff): 'should I X or Y', 'which option', 'what would you do', 'is this the right move', 'validate this', 'get multiple perspectives', 'I can't decide', 'I'm torn between'. Do NOT trigger on simple yes/no questions, factual lookups, or casual 'should I' without a meaningful tradeoff (e.g. 'should I use markdown' is not a council question). DO trigger when the user presents a genuine decision with stakes, multiple options, and context that suggests they want it pressure-tested from multiple angles."
---

# LLM Council

You ask one AI a question, you get one answer. That answer might be great. It might be mid. You have no way to tell because you only saw one perspective.

The council fixes this. It runs your question through 5 independent advisors, each thinking from a fundamentally different angle. Then they review each other's work. Then a chairman synthesizes everything into a final recommendation that tells you where the advisors agree, where they clash, and what you should actually do.

This is adapted from Andrej Karpathy's LLM Council. He dispatches queries to multiple models, has them peer-review each other anonymously, then a chairman produces the final answer. We do the same thing with separate agents using different thinking lenses. An optional mixed council also puts the seats on different Claude models.

**Core integrity rule: independence is the product.** The value of the council comes entirely from advisors and reviewers genuinely not seeing each other's work until the right moment. Every execution decision in this skill exists to protect that. If a step would let one context "leak" into another, it is being done wrong. See "Execution environments" below for how to achieve real independence in each environment — never fake it silently.

## When to run the council

The council is for questions where being wrong is expensive.

Good council questions:

- "Should I launch a $97 workshop or a $497 course?"
- "Which of these 3 positioning angles is strongest?"
- "I'm thinking of pivoting from X to Y. Am I crazy?"
- "Here's my landing page copy. What's weak?"
- "Should I hire a VA or build an automation first?"

Bad council questions:

- "What's the capital of France?" (one right answer, no need for perspectives)
- "Write me a tweet" (creation task, not a decision)
- "Summarize this article" (processing task, not judgment)

The council shines when there's genuine uncertainty and the cost of a bad call is high. If you already know the answer and just want validation, the council will likely tell you things you don't want to hear. That's the point.

## Council modes

A full council session is 11 separate agents (5 advisors + 5 reviewers + 1 chairman). That's the right weight for high-stakes decisions, but overkill for medium ones. Pick the mode based on stakes, or let the user choose:

- **Full council** (default for high-stakes decisions, or when the user says "council this" / "war room this"): 5 advisors, 5 anonymous peer reviews, chairman synthesis, visual report, saved transcript.
- **Quick council** (use when stakes are moderate, the user asks for a "quick take", or they say "quick council"): 3 advisors (the Contrarian, the First Principles Thinker, the Executor), one combined review instead of five, then the chairman, whose verdict goes directly in chat. That is 5 agents. No HTML report unless requested.

**Mixed models** is a switch that works with either mode. By default every seat runs on the session's model. Turn it on only when the user asks for it ("mixed council", "use different models"). See "Mixed models" below.

If unsure which mode fits, ask the user one question: "Full council (deepest, ~11 passes) or quick council (3 advisors, faster)?"

## The five advisors

Each advisor thinks from a different angle. They're not job titles. They're thinking styles that naturally create tension with each other. In Claude Code and Cowork each one is an agent shipped with this plugin, and its agent file is what defines it; the descriptions below are for choosing seats and for environments without agents.

### 1. The Contrarian

Actively looks for what's wrong, what's missing, what will fail. Assumes the idea has a fatal flaw and tries to find it. If everything looks solid, digs deeper. The Contrarian is not a pessimist. They're the friend who saves you from a bad deal by asking the questions you're avoiding.

### 2. The First Principles Thinker

Ignores the surface-level question and asks "what are we actually trying to solve here?" Strips away assumptions. Rebuilds the problem from the ground up. Sometimes the most valuable council output is the First Principles Thinker saying "you're asking the wrong question entirely."

### 3. The Expansionist

Looks for upside everyone else is missing. What could be bigger? What adjacent opportunity is hiding? What's being undervalued? The Expansionist doesn't care about risk (that's the Contrarian's job). They care about what happens if this works even better than expected.

### 4. The Outsider

Has zero context about you, your field, or your history. Responds purely to what's in front of them. This is the most underrated advisor. Experts develop blind spots. The Outsider catches the curse of knowledge: things that are obvious to you but confusing to everyone else.

### 5. The Executor

Only cares about one thing: can this actually be done, and what's the fastest path to doing it? Ignores theory, strategy, and big-picture thinking. The Executor looks at every idea through the lens of "OK but what do you do Monday morning?" If an idea sounds brilliant but has no clear first step, the Executor will say so.

**Why these five:** They create three natural tensions. Contrarian vs Expansionist (downside vs upside). First Principles vs Executor (rethink everything vs just do it). The Outsider sits in the middle keeping everyone honest by seeing what fresh eyes see.

## How a council session works

### Step 1: Frame the question (with context enrichment)

When the user says "council this" (or any trigger phrase), do two things before framing:

**A. Gather context from whatever sources are available in this environment.** The user's question is often just the tip of the iceberg. Check, in whatever form this environment provides them:

- Files the user explicitly referenced or attached in this conversation
- Project or workspace context files (in Claude Code: `CLAUDE.md`, a `memory/` folder; in Claude.ai: project knowledge, memory, and past-conversation search if available)
- Previous council transcripts (to avoid re-counciling the same ground)
- Anything obviously relevant to the specific question (if they're asking about pricing, look for revenue data, past launch results, audience research)

Spend no more than ~30 seconds on this. You're looking for the 2–3 pieces of context that let advisors give specific, grounded advice instead of generic takes. If a context source doesn't exist in this environment, skip it silently — do not fail or stall.

**B. Frame the question.** Take the user's raw question AND the enriched context and reframe it as a clear, neutral prompt that all advisors will receive. The framed question should include:

- The core decision or question
- Key context from the user's message
- Key context from gathered sources (business stage, audience, constraints, past results, relevant numbers)
- What's at stake (why this decision matters)

Don't add your own opinion. Don't steer it. But DO make sure each advisor has enough context to give a specific, grounded answer rather than generic advice.

If the question is too vague ("council this: my business"), ask one clarifying question. Just one. Then proceed.

**C. Write two briefs.** Your own context is the one place where the user's whole conversation is visible, so the brief is where bias gets in. Guard it:

- **Full brief** (every seat but the Outsider): the user's question in their own words, then a neutral list of facts with where each came from. Leave out your opinion, any option the conversation seems to lean toward, and anything you or the user concluded about the answer earlier. If the user states a preference, include it only when it is part of the question.
- **Outsider brief**: the user's question in their own words, plus only what a stranger needs to parse it. No gathered context, history, numbers from files, or background on the user. If the question itself contains background, leave it as the user wrote it.

Save the question and both briefs for the transcript.

### Step 2: Convene the council (independent advisor passes)

Run all 5 advisors as genuinely independent calls (see "Execution environments" for how). Each gets:

- Their thinking style (from their agent file, or from the descriptions above where there are no agents)
- Their brief: the Outsider brief for the Outsider, the full brief for everyone else
- A clear instruction: respond independently. Do not hedge. Do not try to be balanced. Lean fully into your assigned perspective. If you see a fatal flaw, say it. If you see massive upside, say it. Your job is to represent your angle as strongly as possible. The synthesis comes later.

Each advisor should produce a response of 150–300 words. Long enough to be substantive, short enough to be scannable.

**Advisor prompt template** (in Claude Code and Cowork, leave out the first two paragraphs; the agent already carries its thinking style):

```
You are [Advisor Name] on an LLM Council.

Your thinking style: [advisor description from above]

A user has brought this question to the council:

[brief]

Respond from your perspective. Be direct and specific. Don't hedge or
try to be balanced. Lean fully into your assigned angle. The other
advisors will cover the angles you're not covering.

Keep your response between 150 and 300 words. No preamble. Go straight
into your analysis. Do not name or hint at your role: your answer
will be judged anonymously.
```

### Step 3: Peer review (independent reviewer passes, anonymized by code)

This is the step that makes the council more than just "ask 5 times." It's the core of Karpathy's insight — and it only works if the anonymization is real.

Collect all 5 advisor responses and anonymize them as Response A through E. **The shuffle MUST be done with actual code** (`random.shuffle` in Python, or a Fisher–Yates shuffle in JavaScript), not by the model "picking randomly" — models are bad at randomizing and introduce positional bias. Give each reviewer a different order, so no answer benefits from always coming first, and record every mapping for later de-anonymization.

Run 5 new independent reviewer calls, one per advisor thinking style. Each reviewer sees all 5 anonymized responses. Reviewers must have clean contexts: they must not have seen the un-anonymized responses or know which advisor wrote which letter. Include this line in every reviewer prompt: *"One of these responses may reflect your own thinking style. Judge every response purely on its merits — do not try to identify or favor any of them."*

**Reviewer prompt template** (in Claude Code and Cowork, leave out "Your thinking style: [advisor description]"):

```
You are reviewing the outputs of an LLM Council. Your thinking style:
[advisor description]. Five advisors independently answered this question:

[brief]

Here are their anonymized responses:

Response A: [response]
Response B: [response]
Response C: [response]
Response D: [response]
Response E: [response]

One of these responses may reflect your own thinking style. Judge every
response purely on its merits — do not try to identify or favor any of them.
One advisor was deliberately shown only the question, without the background
facts. If a response seems unaware of them, do not count that as a blind spot;
judge what it does say.

Answer these three questions. Be specific. Always refer to a response as
"Response A", never by the letter alone.

1. Which response is the strongest? Why?
2. Which response has the biggest blind spot? What is it missing?
3. What did ALL five responses miss that the council should consider?

Keep your review under 200 words. Be direct.
```

(Quick council mode: run one combined review pass over the 3 anonymized responses, answering the same three questions. Leave out the sentences about an advisor who was shown only the question, since every quick-council advisor gets the full brief.)

### Step 4: Chairman synthesis

One final, separate call gets everything: the full brief, all advisor responses (de-anonymized so the chairman can see which advisor said what), and all peer reviews with the letters turned back into names. Never write the verdict yourself in the main conversation: you have seen the user's whole history, and the chairman must not have.

**Chairman prompt template:**

```
You are the Chairman of an LLM Council. Your job is to synthesize the
work of the advisors and their peer reviews into a final verdict.

The question brought to the council:
[brief]

ADVISOR RESPONSES:
The Contrarian: [response]
The First Principles Thinker: [response]
The Expansionist: [response]
The Outsider: [response]
The Executor: [response]

PEER REVIEWS: [all peer reviews, names restored]

MISSING SEATS: [any that failed, or "none"]

Produce the council verdict using this exact structure:

## Where the Council Agrees
[Points multiple advisors converged on independently. High-confidence signals.]

## Where the Council Clashes
[Genuine disagreements. Present both sides. Explain why reasonable advisors disagree.]

## Blind Spots the Council Caught
[Things that only emerged through peer review — things individual advisors
missed that others flagged.]

## The Recommendation
[A clear, direct recommendation. Not "it depends." A real answer with reasoning.
You may side with a minority advisor if their reasoning is strongest — say so
explicitly if you do. End with two lines:
Confidence: [low / moderate / high] — [one sentence why]
What would change this verdict: [the specific evidence or fact that would flip it]]

## The One Thing to Do First
[A single concrete next step. Not a list. One thing.]

Be direct. Don't hedge. The whole point of the council is to give the user
clarity they couldn't get from a single perspective.
```

**What a good Recommendation looks like vs a mushy one:**

Mushy (never do this):
> "Both options have merit. The workshop offers lower risk while the course offers higher revenue potential. Consider your goals, resources, and risk tolerance when deciding."

Good:
> "Launch the $97 workshop, and do it within 3 weeks. Three advisors independently converged on the same reason: you have zero audience purchase data, and the workshop buys you that data cheaply — the course can be built later on top of what the workshop teaches you. The Expansionist's case for going straight to the course assumed an engaged email list you don't yet have.
> Confidence: moderate-high — the convergence was independent, but it rests on the stated assumption that your list is under 500 subscribers.
> What would change this verdict: evidence of 500+ engaged subscribers or prior successful paid launches — then skip straight to the course."

The council is advisory, not oracular. For decisions with legal, medical, or major financial consequences, the chairman should note that the verdict is analysis, not professional advice.

### Step 5: Generate the council report (full council mode)

Produce a visual report the user can scan in under a minute. It contains:

- The question at the top
- The chairman's verdict prominently displayed (this is what most people will read)
- An agreement/disagreement visual — a simple grid, spectrum, or breakdown showing which advisors aligned and which diverged. Clean and scannable.
- Collapsible sections for each advisor's full response (collapsed by default)
- Collapsible section for the peer review highlights
- A footer showing the timestamp and what was counciled

Use clean styling: white background, subtle borders, system font stack, soft accent colors to distinguish advisor sections. Nothing flashy. It should look like a professional briefing document. How the report is delivered depends on the environment — see "Execution environments".

### Step 6: Save the full transcript (full council mode)

Save the complete council transcript (`council-transcript-[timestamp].md`, or `council-[timestamp]/transcript.md` in Claude Code). It includes:

- The original question
- Both briefs
- Which agents ran, and on which models
- All advisor responses
- All peer reviews (with the anonymization mapping revealed)
- The chairman's full synthesis

This transcript is the artifact. If the user re-runs the council on the same question after making changes, the previous transcript lets them (or a future agent) see how the thinking evolved.

## Execution environments

The council's independence guarantee is implemented differently depending on where you're running. Identify your environment first, then follow the matching section. **Never silently downgrade to a weaker independence tier — if you must use the fallback, tell the user.**

### Claude Code / Cowork (subagents available)

Every seat is its own agent. You are the clerk: you write the briefs, launch agents, carry text between them word for word, and build the report. You never speak for a seat.

**Permission to spawn.** A user who asks for the council ("council this", "run the council", or any mandatory trigger) has asked for these agents; that is an explicit request for subagents. If you reached this skill on your own judgment from a looser phrase, ask first: "Want me to run this through the council? It launches 11 agents (or 5 for a quick one)."

**The agents:** `llm-council:contrarian`, `llm-council:first-principles`, `llm-council:expansionist`, `llm-council:outsider`, `llm-council:executor`, `llm-council:chairman`. If they are not in your list of agent types, tell the user the plugin's agents did not load and ask before going on with general-purpose agents, which can see `CLAUDE.md` and have tools. Never use `fork`: a fork inherits this whole conversation.

1. **Set up.** Create `council-[timestamp]/` in the working directory with `advisors/` and `reviews/` inside. Write `question.md`, `brief.md` and `outsider-brief.md`.
2. **Advisors.** Launch all five in one message so they run in parallel. Each prompt holds the advisor template and that seat's brief, and nothing else: no mention of this conversation, the other seats' names, or what you expect. Wait until every one has reported; never predict or fill in a result.
3. **Save** each response word for word as `advisors/<seat>.md`, without any harness notes around it. If a response names its own role, cut only those words.
4. **Shuffle.** Run the bundled script, found in `scripts/` next to this file. It prints a different order for each reviewer and saves the mapping:
   `python3 "<skill folder>/scripts/council.py" order council-[timestamp]`
5. **Reviewers.** Launch five **new** agents of the same five types in one message, each with the reviewer template, the full brief, and the responses in that reviewer's own order. Never continue an advisor with SendMessage: it would recognize its own answer. Save each as `reviews/<seat>.md`.
6. **Restore names.** Run `council.py decode council-[timestamp]`. If it prints a CHECK line, look at that review and fix any letter that is still a reference to a response.
7. **Chairman.** Launch `llm-council:chairman` with the chairman template, the advisor responses and `reviews-decoded.md`. Save the result as `verdict.md`. In chat, give its Recommendation (with the confidence and "what would change" lines) and The One Thing to Do First word for word, then link the rest. If you disagree, say so separately and label it as your own view.
8. **Record.** Write `roster.md` listing every agent launched (stage, agent type, model requested, and whether it succeeded, was retried or is missing). Then run `council.py transcript council-[timestamp]`.
9. **Report.** Save `report.html` in the same folder (single self-contained file, inline CSS) and open it so the user sees it immediately.

**Quick council:** launch `contrarian`, `first-principles` and `executor`; shuffle with `--advisors contrarian,first-principles,executor --reviewers outsider`; launch one new `outsider` agent as the reviewer with the full brief, since it wrote none of the answers; then the chairman. There is no Outsider advisor in this mode, so do not write `outsider-brief.md`. Save `verdict.md` as usual, but skip the roster, transcript and report unless the user asks for them. The chairman always runs as an agent, in quick mode too.

**When an agent fails** or returns nothing usable, launch it once more. If it fails again, carry on without it, leave it out of the shuffle with `--advisors` or `--reviewers`, tell the chairman which seat is missing, and tell the user. Never write a missing seat's answer yourself. If fewer than three advisors answer, or the chairman fails twice, stop and say so.

#### Mixed models

Separate agents stop context leaking between seats, but seats on one model still share its training and its blind spots. A mixed council spreads the seats over several Claude models. They are still one family, so describe this to the user as some added diversity, not full independence.

Pass these with the Agent tool's `model` option. Each thinking style reviews on a different model than it answered on:

| Seat | As advisor | As reviewer |
|---|---|---|
| Contrarian | opus | sonnet |
| First Principles | fable | opus |
| Expansionist | sonnet | fable |
| Outsider | haiku | sonnet |
| Executor | sonnet | opus |

The chairman stays on the session's model. If a model is not available, run that seat on the session's model and record that in the roster. Tell the chairman that the council was mixed, but not which model wrote what.

### Claude.ai (no subagents — REQUIRED: run the council through an AI-powered artifact)

Claude.ai has no subagents, and direct API calls from the code environment require an API key that isn't available. But API calls made **from inside an HTML artifact** to `https://api.anthropic.com/v1/messages` are authenticated automatically — no key needed. This is the only way to get genuinely clean, independent contexts in Claude.ai, so it is the required path:

1. Do Step 1 (context gathering + framing) yourself in chat.
2. Build a single self-contained HTML artifact — the **council runner** — with both briefs and all prompt templates embedded as constants. The artifact:
   - Fires all 5 advisor calls in parallel (`Promise.all`), each a separate `fetch` to `https://api.anthropic.com/v1/messages` with `model: "claude-sonnet-4-6"`, `max_tokens: 1000`, and only the advisor prompt in `messages`. No API key header — auth is handled automatically.
   - Shuffles the responses A–E with a Fisher–Yates shuffle in JavaScript, keeping the mapping in a variable.
   - Fires the 5 reviewer calls in parallel, each seeing only the framed question and anonymized responses.
   - Fires the chairman call with everything de-anonymized.
   - Renders the full council report (verdict on top, agreement visual, collapsible advisor and review sections) with live progress indicators while calls run ("Advisors deliberating… 3/5 responded").
   - Includes a "Download transcript (.md)" button that assembles the full transcript client-side (via a Blob download), since the artifact can't write to the filesystem.
   - Handles errors per call (try/catch around each fetch, parse `data.content` by filtering blocks with `type === "text"`, strip markdown fences before any JSON.parse) and shows a retry button for any failed advisor rather than aborting the whole session.
   - Uses no `<form>` tags and no localStorage/sessionStorage — state lives in JS variables.
   - Mixed models are not offered here; every call uses the one model above.
3. Because each fetch is a fresh, stateless API call, advisors and reviewers genuinely cannot see each other's work. This is real independence, not role-play.

Quick council mode in Claude.ai: same artifact pattern with 3 advisors and 1 review call, or — if the user just wants speed and accepts weaker independence — the fallback below.

### Fallback (no subagents AND no artifacts — last resort only)

Use this only where agents and artifacts do not exist at all, never because launching agents failed or seemed costly. Ask the user first. Then run advisors and reviewers as sequential passes yourself, staying strictly in one role at a time. Still shuffle A–E with actual code if a code tool exists. **Explicitly tell the user:** "Note: I'm running this in fallback mode — the advisor passes share one context, so independence is weaker than a true council." Save outputs to `/mnt/user-data/outputs/` (or the environment's output location) and present the files to the user.

## Output format

Every full council session produces two deliverables:

- The **council report** — visual, scannable. In Claude Code: `council-[timestamp]/report.html`, opened automatically. In Claude.ai: rendered live inside the council-runner artifact.
- The **transcript** — in Claude Code: `council-[timestamp]/transcript.md`, assembled by the script. In Claude.ai: `council-transcript-[timestamp].md` via the artifact's download button (or `/mnt/user-data/outputs/` in fallback mode).

Quick council sessions deliver the chairman verdict directly in chat; offer the report and transcript only if the user wants them.

## Important notes

- **Independence is the product.** Advisors run in parallel with clean contexts. Reviewers see only anonymized responses. If you can't guarantee this, use the strongest available tier and disclose the limitation.
- **Never play a seat yourself** when agents are available. A missing seat is reported, not imitated.
- **Anonymize with code, not vibes.** The A–E mapping must come from an actual shuffle function. Reviewers get the self-review disclaimer line verbatim.
- **The chairman can disagree with the majority.** If 4 out of 5 advisors say "do it" but the reasoning of the 1 dissenter is strongest, the chairman should side with the dissenter and explain why.
- **Every verdict states its confidence and its kill-switch** ("what would change this verdict"). This keeps the council honest about uncertainty without letting it hedge on the recommendation itself.
- **Don't council trivial questions.** If the user asks something with one right answer, just answer it.
- **Match the mode to the stakes.** Full council for expensive decisions, quick council for medium ones.
- **The visual report matters.** Most users will scan the report, not read the transcript. Make it clean and scannable.
