# Fraud Case Assistant
 
A prototype that reads a lease-to-own fraud case (structured fields plus an investigator's free-text notes) and recommends **approve**, **escalate** or **decline**, with the facts behind the recommendation. A person makes the final decision.
 
The model runs locally through [Ollama](https://ollama.com), so no case data leaves the machine. All cases are synthetic; no real customer, merchant or employer data was used.
 
## Why this project
 
Fraud operations teams spend much of their day reading case notes and deciding what to do with them. Language models are good at reading messy text, but they sound confident when they're wrong. The goal here was less to build a tool than to **measure** one: how often does it agree with an experienced investigator, and what kind of mistakes does it make?
 
## How it works
 
1. `cases.json` holds 16 synthetic cases, merchant and customer, each with my own verdict (`expected_action`) and the facts that drive it (`key_facts`).
2. `assistant.py` sends each case to the model. **Only the case facts are sent**: the verdict and key facts stay hidden, so the model can't copy the answer.
3. The model answers in a fixed format (`ACTION:` plus reasons). The script extracts the action and builds a confusion matrix against my verdicts.
 
### The test set
 
| Expected action | Cases | What they test |
|---|---|---|
| Decline | 7 | Clear fraud: shared identities, phantom inventory, synthetic IDs, altered documents, remote access from overseas |
| Approve | 4 | Cases that look suspicious but have a verified innocent explanation |
| Escalate | 5 | Missing or pending information, or evidence that points both ways |
 
The hard cases are deliberate: innocent cases that trip fraud rules, clean-looking cases with one buried red flag, and cases where the right answer is "a person needs to look at this."
 
## Results
 
| Version | Model | Matched my verdict | Declines caught | Fraud approved |
|---|---|---|---|---|
| Baseline: always escalate | none | 5 / 16 | 0 / 7 | 0 |
| First prompt | Llama 3.2 (3B) | 5 / 16 (3 runs) | 0 / 7 | 0 |
| Rules prompt | Llama 3.2 (3B) | 11 / 16 (2 runs) | 6–7 / 7 | 0–1 |
| Principles prompt | Llama 3.2 (3B) | 6–10 / 16 (3 runs) | 0–4 / 7 | 1 |
| **Principles prompt** | **Llama 3.1 (8B)** | **10–13 / 16 (4 runs, avg 11.5)** | **5–7 / 7** | **0 in every run** |
 
### What I learned
 
**1. A model that always escalates looks safe but does nothing.** The first prompt escalated all 48 answers across three runs. It found the right red flags every time but never committed. It scored exactly the same as a rule that sends every case to a person, so it would save investigators no time. Measuring against that baseline is what showed the problem.
 
**2. The rules prompt was overfitted.** To push the model toward decisions, I wrote explicit decline and approve rules, refined with an AI assistant. It scored 11 / 16, but on review most of the rules described specific test cases, and its two worked examples were near copies of them. It was being tested on its own training data. The score said how well the model followed instructions, not how well it would judge a case it hadn't seen. In model risk terms, this one would be sent back.
 
**3. Principles generalize; specific rules don't.** I replaced the rules with general guidance on how an investigator weighs evidence (trust signals, signs of deception, missing data, conflicting evidence) and a taxonomy of lease-to-own fraud types, with nothing taken from the test cases.
 
**4. Model size mattered more than prompt wording.** On the 3B model the principles prompt was unstable: 6 to 10 out of 16 depending on small wording changes. The same prompt on the 8B model scored 10 to 13 out of 16 across four runs (average 11.5) and **never approved a fraud case or a case that needed review**. Most of its misses were the cheaper kind: good customers escalated for review, or uncertain cases declined. One good customer was declined in one run.
 
**6. One run isn't a result.** Four runs of the same prompt and model ranged from 10 to 13. Comparing prompts on single runs would have been comparing noise. The stable finding across runs is the pattern of errors, not the exact score.
 
**5. Formatting bugs are real bugs.** An early version joined every line of the prompt into one run-on sentence (adjacent Python strings concatenate with no separator). Fixing it changed the model's behavior noticeably.
 
## Limitations
 
- **16 cases is a small sample**, and one or two cases swing the score by more than 10 percentage points.
- **Results come from two to four runs per version.** The model's answers vary between runs on the same input, especially its reasons.
- **No held-out set yet.** The principles prompt was written after I'd seen all 16 cases, so even it isn't a fully independent test.
- **Reasons aren't checked.** The model sometimes misread a case (for example, saying an address didn't match when the notes said it did) or attributed a customer's facts to a merchant.
- **The output format isn't enforced.** It was asked for two reasons and gave two to four.
 
## Next steps
 
1. **A held-out set:** 10 new cases written without reference to the prompt, including fraud patterns not in the taxonomy.
2. **Run each version more times** (10 or more) and report the range and average.
3. **Separate reading from deciding.** Have the model extract facts into fixed fields (shared identity, refused verification, verified explanation, pending check), and let code apply the decision policy. That makes every decline explainable and every policy change reviewable without re-prompting.
4. **Guardrails:** check that every cited fact appears in the case, enforce structured output, and send any invalid answer to a person.
5. **Human in the loop:** an investigator accepts or overrides each recommendation, and every input, output, model version and override is logged.
6. **Measure inter-rater agreement:** have a second investigator label the cases. The realistic target is agreeing with experienced investigators about as often as they agree with each other.
 
## Running it
 
Requirements: Python 3.12, [Ollama](https://ollama.com), and about 5 GB of disk for the 8B model.
 
```bash
ollama pull llama3.1:8b
 
git clone https://github.com/hernanmaldonado/fraud-case-assistant.git
cd fraud-case-assistant
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
 
python3 assistant.py
```
 
The script prints each case's recommendation next to the expected action, then the confusion matrix.
 
## Files
 
| File | Purpose |
|---|---|
| `assistant.py` | Prompt, model calls and scoring |
| `cases.json` | 16 synthetic cases with expected actions |
| `requirements.txt` | Python dependencies |

