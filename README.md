# yaadHai? 🧠

**Learn today. Remember tomorrow.**

Ever understood something perfectly at night, only to wake up the next morning with absolutely no idea what it was? Yeah, that's what yaadHai? is here for.

yaadHai? is an AI tutor that helps you learn concepts and revise them before you forget. Instead of making you revise everything every day, it learns when to quiz you using reinforcement learning (RL).

Built as part of **Winter in Data Science (WiDS), Analytics Club, IIT Bombay**, under the Re-Mind project.

## How does it work?

1. **Ask a question.** Gemini explains the concept, either directly or by guiding you towards the answer.
2. **Learn something.** The tutor saves the important concept from your conversation.
3. **Go live your life.** The RL agent decides when you should revise: after 1, 2, 4, 7, 14 or 30 days.
4. **Take a quick quiz.** Gemini checks your answer and grades it as Forgot, Hard or Easy.
5. **Repeat.** The agent learns from your performance and adjusts its scheduling decisions.

Basically, Gemini does the teaching. RL handles the revision schedule. You do the remembering. Hopefully.

## Where does reinforcement learning come in?

The agent uses a **Q-table** — essentially a small scoreboard that tells it which revision intervals have worked well in different situations.

It looks at your recent recall grade and how many times in a row you've remembered a concept. It rewards successful recall after longer gaps and penalizes forgetting.

Before you start, the agent is trained on simulated students so it doesn't have to figure everything out from scratch. During actual use, its working Q-table learns from your quiz results. The original pretrained table stays unchanged.

The local version stores your progress in JSON files.

## What else is inside?

- **Direct and Socratic modes:** Get an explanation or work towards the answer yourself.
- **Analytics:** See your recall performance and how your Q-table changes over time.
- **Interactive RL playground:** Watch an agent learn from scratch, without touching your actual progress.
- **Leitner mode:** Try a traditional spaced repetition scheduler for comparison.

## Does it actually work?

Here's how the original pretrained agent performed in our simulated benchmark:

| Scheduler | Average reviews ↓ | Retention ↑ | Exam pass ↑ |
|---|---:|---:|---:|
| Every 2 days | 30.00 | 97.14% | 99.05% |
| Every 4 days | 15.00 | 82.45% | 80.85% |
| Leitner | 9.79 | 93.59% | 94.20% |
| Advanced Leitner | 9.35 | 91.19% | 91.35% |
| **RL (yaadHai?)** | **11.89** | **97.04%** | **98.45%** |

The RL agent achieved nearly the same retention as revising every two days, with about **60% fewer reviews**. It also achieved higher retention than Leitner, although it needed more reviews.

These are simulation results, not results from real student trials.

## Run it locally

Clone this repository, open its folder in your terminal, and run:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, use `.venv\Scripts\Activate.ps1` to activate the environment and `Copy-Item .env.example .env` to copy the configuration.

Get a [Gemini API key](https://aistudio.google.com/apikey) and add it to `.env`:

```env
GEMINI_API_KEY=your_api_key_here
REMIND_DAY_SECONDS=60
```

Initialize your working Q-table (this won't overwrite existing progress):

```bash
python -c "from pathlib import Path; import shutil; p=Path('data/q_table.json'); p.parent.mkdir(exist_ok=True); shutil.copyfile('q_table.json', p) if not p.exists() else None"
```

Start the app:

```bash
python -m streamlit run streamlit_app.py
```

For the demo, one simulated day lasts 60 seconds. Because nobody wants to wait an actual month to test a button.

To reproduce the scheduler benchmark, run `python benchmark.py`.

## Built with

Python · Streamlit · Google Gemini · Plotly · Q-learning · JSON

## Acknowledgements

Based on the [Re-Mind WiDS course](https://github.com/suff-yan/REMIND). Thanks to the mentors and Analytics Club, IIT Bombay.

---

*For everyone who has ever said "I'll definitely remember this tomorrow."*
