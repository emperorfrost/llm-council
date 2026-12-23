# LLM Council

Run a hard decision through five AI advisors who can't see each other's work. They answer separately, review each other anonymously, and a separate chairman writes the verdict. Adapted from Andrej Karpathy's LLM Council.

## Install

In Claude Code:

```
/plugin marketplace add emperorfrost/llm-council
/plugin install llm-council@llm-council-marketplace
```

Start a new session afterwards so the agents load.

## Use it

Ask in plain words:

| Say | What runs |
|---|---|
| "Council this: should I ...?" | Full council: 5 advisors, 5 reviewers, 1 chairman (11 agents), plus a report and transcript |
| "Quick council this: ..." | 3 advisors, 1 reviewer, 1 chairman (5 agents), verdict in chat |
| "Mixed council this: ..." | Either size, with the seats spread over several Claude models |

It suits decisions with real stakes and more than one sensible answer. It is a poor fit for facts, summaries or writing tasks.

## The advisors

- **Contrarian** looks for the fatal flaw.
- **First Principles Thinker** asks whether it is the right question.
- **Expansionist** looks for missed upside.
- **Outsider** sees only your question, with none of the background.
- **Executor** asks what happens Monday morning.

## How they are kept apart

- Every seat is its own agent, with no tools, no view of your conversation, and no `CLAUDE.md`.
- Reviewers are new agents. Each sees the answers in a different order, shuffled by a script.
- A seat that fails twice is reported as missing, never imitated.

Two limits remain. Your main chat writes the brief the advisors read, so its framing matters; each run saves it as `brief.md` for you to check. And all seats are Claude models, so they can share blind spots, even in a mixed council.

## Requirements

- Claude Code, and Python 3 for the shuffle and transcript script.
- In claude.ai chat, which has no agents, the skill runs the council through an artifact instead.
- Each agent counts toward your usage. If a model in a mixed council is unavailable to you, that seat uses your session's model.

Full runs save their files in a `council-[timestamp]/` folder in your working directory. Those files contain your question and background facts, so check them before sharing.

The council gives analysis, not legal, medical or financial advice.

## Credits

The LLM Council concept was introduced by [Andrej Karpathy](https://github.com/karpathy/llm-council): several models answer, review each other anonymously, and a chairman combines the result. [emperorfrost](https://github.com/emperorfrost) developed it into this Claude Code plugin, with isolated agents, five thinking styles, a separate Outsider brief, and quick and mixed-model modes. This is an independent project, not affiliated with or endorsed by Andrej Karpathy.

## License

MIT. See [LICENSE](LICENSE).
