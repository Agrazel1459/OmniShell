# Getting Started

1. `make install-dev`
2. Copy `config/models.example.json` to `models.json` and fill in endpoints.
3. `export OPENROUTER_API_KEY=...` (or whatever env var your config references)
4. `omnishell plan "your objective here"`
5. `omnishell run`
6. `omnishell status`

Re-run step 5 as many times as needed — each call resumes from
`state/plan.json` + the last checkpoint.
