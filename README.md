# RJ Mini Pipeline — Your Raymond James Simulator
### A complete banking data + ML pipeline you run, break, fix, and learn from

This project is a miniature of your actual job: banking transactions land as files, flow through a validated pipeline into a warehouse, train a fraud-detection model, get retrained behind an evaluation gate, and are scored in real time. Every folder stands in for a real AWS service you'll use at Raymond James.

| This project | Stands in for | At Raymond James |
|---|---|---|
| `data/raw/` | S3 landing bucket | where source systems drop files |
| `src/pipeline/validate.py` + `transform.py` | Glue ETL jobs | cleaning + feature engineering |
| `warehouse/finance.db` (SQLite) | Redshift | the analytical warehouse |
| `run_pipeline.py` | Airflow DAG | sequences the stages |
| `models/fraud_model.pkl` | model artifact in S3/registry | the FILE the training code produces |
| `src/ml/score_stream.py` | real-time inference endpoint | scoring live events |
| `.github/workflows/ci.yml` | their CI/CD pipeline | tests + build on every push |
| `terraform/main.tf` | their Terraform | infrastructure as code (read-level) |
| `Dockerfile` | their container builds | reproducible packaging |

---

## PART 1 — Setup (do this once, ~30 minutes)

All commands run in **WSL Ubuntu** (`wsl -d Ubuntu`, then `cd ~`).

**Step 1. Get the project into WSL.** Copy the zip into your WSL home and unzip:
```bash
cd ~
# if the zip is in your Windows Downloads:
cp /mnt/c/Users/gopal/Downloads/rj-mini-pipeline.zip .
unzip rj-mini-pipeline.zip
cd rj-mini-pipeline
```

**Step 2. Install Python dependencies.**
```bash
sudo apt update
sudo apt install python3-pip python3-venv -y
python3 -m venv venv
source venv/bin/activate        # do this every session — prompt shows (venv)
pip install -r requirements.txt
```
A `venv` is an isolated Python environment for this project — using one instead of installing globally is itself a senior habit.

**Step 3. Verify.**
```bash
python3 run_pipeline.py
```
You should see the four stages run and rows land in the warehouse. If you do, setup is done.

---

## PART 2 — The Learning Loop (your day-by-day)

### Day 1 — Own the pipeline (the answers to "what code lies inside a pipeline")

Run it, then read it, in this order — each file is short and heavily commented:

1. `run_pipeline.py` — the orchestrator. This is what Airflow does: sequence stages, stop on failure.
2. `src/pipeline/generate_data.py` — the fake source system (includes deliberately bad rows).
3. `src/pipeline/validate.py` — the data-quality gate. Bad rows go to quarantine, never silently dropped. **This mirrors your Amazon work.**
4. `src/pipeline/transform.py` — feature engineering (Glue's job).
5. `src/pipeline/load.py` — append to the warehouse with a `batch_id` for lineage.

Then run it three more times and query the warehouse with the SQL you practiced:
```bash
python3 run_pipeline.py
sqlite3 warehouse/finance.db   # if missing: sudo apt install sqlite3 -y
```
```sql
SELECT batch_id, COUNT(*) FROM transactions GROUP BY batch_id;
SELECT category, COUNT(*) AS n, ROUND(AVG(amount),2) AS avg_amt
FROM transactions GROUP BY category ORDER BY n DESC;
SELECT COUNT(*) FROM transactions WHERE is_fraud = 1;
.quit
```

**Break it on purpose (best learning of the day):** open `src/pipeline/validate.py`, change something (e.g. make the required-columns list wrong), run the pipeline, watch it fail, read the error, fix it. That loop — break, read error, fix — is the daily reality of pipeline work.

**"What lines would I change in real work?"** Almost always: the validation rules (new required field), the transform logic (new feature), or the source/destination paths (new bucket, new table). You almost never rewrite a pipeline; you adjust its rules. Now you know where those rules live.

### Day 2 — Own the ML lifecycle

1. **Train:** `python3 src/ml/train.py` — read it after running. Note: the OUTPUT is `models/fraud_model.pkl`, a **file**. The code lives in Git; the artifact does not. That's the code-vs-artifact distinction.
2. **Retrain with the gate:** run the pipeline twice more (new data), then:
```bash
python3 src/ml/retrain.py
```
Read the output: champion vs challenger F1, and the gate decision. The old model is kept as `.previous` — that's your rollback. **This is the champion/challenger pattern you'll describe at work.**
3. **Real-time scoring — the two-terminal exercise (do not skip):**
   - Terminal 1: `tail -f logs/alerts.log`
   - Terminal 2: `python3 src/ml/score_stream.py`
   Watch fraud alerts appear live in terminal 1. **This is exactly how you'll watch production systems at Raymond James.** "Handling real-time data" = model loaded once, events scored one at a time in milliseconds, alerts streamed to a log someone is tailing.

**How is the pipeline different from the model?** The pipeline moves and shapes DATA (runs on schedule, always the same logic). The model is a trained ARTIFACT that makes predictions (changes only when retrained and gate-passed). The pipeline feeds the model; they are separate things on separate rhythms.

### Day 3 — GitHub + CI/CD (your first real pipeline run)

1. Create a free account at github.com. Then in WSL:
```bash
sudo apt install git -y
git config --global user.name "Ram Gopal"
git config --global user.email "your-email@example.com"
cd ~/rj-mini-pipeline
git init
git add .
git commit -m "Initial commit: banking pipeline with ML retraining"
```
2. On github.com: New repository → name `rj-mini-pipeline` → create (no README). Then follow GitHub's "push an existing repository" instructions (it shows the exact 3 commands with your username; use a Personal Access Token when asked for a password — Settings → Developer settings → Tokens).
3. **The magic moment:** after pushing, open your repo → **Actions** tab. GitHub found `.github/workflows/ci.yml` and is RUNNING YOUR CI/CD PIPELINE right now: fresh VM, installs deps, runs your tests, smoke-runs the pipeline, builds Docker. Click into the run and watch each step's logs.
4. Now do the real workflow you drilled in theory:
```bash
git checkout -b improve-validation
# edit validate.py — e.g. also reject negative amounts:
#   neg = pd.to_numeric(df["amount"], errors="coerce") < 0
#   problems[neg.fillna(False)] += "negative_amount;"
git add . && git commit -m "Reject negative amounts in validation"
git push -u origin improve-validation
```
On GitHub: open a **Pull Request** from your branch → watch CI run on the PR → **Merge**. You have now personally done: branch → change → PR → CI green → merge. That is the entire Git workflow from your interview prep, done with your own hands.

**Daily Git you'll actually use:** `git status`, `git pull`, `git checkout -b name`, `git add .`, `git commit -m ""`, `git push`, `git log --oneline`.

### Day 4 — Docker, Terraform (read-level), and optional real AWS

1. **Docker.** In Docker Desktop → Settings → Resources → **WSL Integration** → enable for Ubuntu → Apply (this fixes your earlier "permission denied"). Then:
```bash
cd ~/rj-mini-pipeline
docker build -t rj-mini-pipeline .
docker run rj-mini-pipeline                       # runs the pipeline inside the container
docker run rj-mini-pipeline python3 -m pytest tests/ -q
```
Read the `Dockerfile` line by line — it's 7 lines and each is commented. You now understand containers by having built and run one.
2. **Terraform.** Just READ `terraform/main.tf`. It declares: an S3 bucket, public access blocked, encryption on, a Glue database — with the plan/apply workflow explained in comments. Reading-level is all you need for day one.
3. **Optional — real AWS (only if you want; keep it tiny).** Create a free-tier account → **immediately set a billing alarm** (Billing → Budgets → $1 alert) → create an IAM user with S3-only access → `aws configure` in WSL → create one bucket in the console → then:
```bash
pip install boto3
python3 src/pipeline/s3_bridge.py upload your-bucket-name
python3 src/pipeline/s3_bridge.py list your-bucket-name
aws s3 ls s3://your-bucket-name/landing/
```
That's a genuine service-to-service moment: your code → real S3 → CLI verification. Delete the bucket after. If you skip this, nothing else in the project breaks.

---

## PART 3 — Senior habits this project just taught you

Quarantine bad data, never silently drop it. Never promote a model without beating the champion on the same test data. Keep the previous model for rollback. Batch IDs on every load = lineage. Tests run before anything ships (`needs: test` in ci.yml). Containers freeze the environment. Infrastructure is code you read and plan before applying. Block public access and encrypt by default. `tail -f` a log while a system runs. Small commits with clear messages, changes through PRs.

And the framing for your first weeks: your job is not to rewrite pipelines — it's to know **where the rules live** (validation, transform, config), change them safely on a branch, prove it with CI, and merge. That's what "working on pipelines" means day to day.
