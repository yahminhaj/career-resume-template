# Written application answers & prose checks

Standards for free-text form questions ("Why this role?", "Tell us about a project", "Anything
else to add?") and cover letters. Adapted from `azizu06/job-agent` (MIT License; see
[THIRD_PARTY_NOTICES.md](https://github.com/yahminhaj/career-resume-template/blob/main/THIRD_PARTY_NOTICES.md)).

If `profile.md` specifies personal writing rules, `profile.md` wins. Non-negotiable factual rules
from [`AGENTS.md`](../../AGENTS.md) always apply.

## What makes a strong answer

1. **Answer first.** Open on the answer to the question asked — no throat-clearing.
2. **One concrete mechanism.** Show a real decision only this person could describe: what broke or
   mattered, what they changed and why, and the recorded result.
3. **One idea per answer.** Pick the single strongest story instead of cramming three résumé
   bullets into 150 words.
4. **Specific nouns beat categories.** "A FastAPI service backed by a Redis feature cache" beats
   "a backend project". Every detail must come from `career-history.md`.
5. **Research serves the story.** At most one fact from the posting per paragraph, explicitly tied
   to the person's own work. Never invent company details.
6. **Vary sentence length.** Mix a longer sentence with a short, plain one.
7. **End on a fact, not a slogan.** Close on the last concrete point or a plain line.
8. **Different evidence per box.** On a single form, never reuse the same project or metric across
   two written questions.

## Target lengths

Respect the field's stated cap (`maxlength`, character or word limit) as a ceiling. When no cap is
given:

- Long written answers: ~150–250 words
- Cover letters: ~250–400 words (or `profile.md`'s **Cover Letter Preferences**)
- Short "a few bullets" prompts: ~50–80 words per point

## AI tells to cut on sight

| Tell | Fix |
|---|---|
| Throat-clearing openers ("I am thrilled to apply", "As a passionate…") | Start with the work |
| Generic flattery ("your innovative culture", "resonates deeply") | Tie one real posting detail to real work, or drop it |
| AI buzzwords (`delve`, `foster`, `landscape`, `pivotal`, `showcase`, `testament`, `underscore`, `crucial`, `robust`, `seamless`, `leverage`, `tapestry`, `realm`, `synergy`, `cutting-edge`, `passionate`, `thrilled`) | Plain word, or cut |
| Selection narration ("one project that stands out", "I'd like to highlight", "comes to mind") | Delete the sentence and start directly with the project |
| Contrastive negation ("not just X, but Y", "more than just X") | State the positive point once |
| Rule of three ("fast, scalable, and reliable") | One or two specific facts |
| Trailing `-ing` chains ("…, driving impact and fostering excellence") | Cut the chain |
| Generic upbeat closers ("I am excited for what lies ahead") | End on a concrete fact |
| Em/en dashes, curly quotes, invisible Unicode, odd spaces | Plain punctuation and straight quotes |

## Automated check (`writecheck.py`)

Run `scripts/job_search/core/writecheck.py` on every drafted form answer (and optionally cover
letters) before typing it into a form:

```sh
# Check one answer against length caps and AI tells (exit 0 = CLEAN)
python3 scripts/job_search/core/writecheck.py check answer.txt --max-chars 1000

# Normalize curly quotes, invisible characters, and odd spaces to a new copy
python3 scripts/job_search/core/writecheck.py check answer.txt --fix answer-clean.txt

# Verify two or more answers on the same form do not repeat the same story or metric
python3 scripts/job_search/core/writecheck.py crossform q1.txt q2.txt --allow "Fernway Energy"

# Measure your own writing samples (sentence length, contractions, openers)
python3 scripts/job_search/core/writecheck.py stats sample1.txt sample2.txt
```

If an employer states that AI help is not allowed on written answers, do not draft or paste the
answer — flag the quote and leave the box for the person.
