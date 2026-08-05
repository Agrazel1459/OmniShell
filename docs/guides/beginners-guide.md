# Beginner's Guide: Installing and Using OmniShell

This guide assumes you have **never used a terminal, Python, or Git before**.
Every step is spelled out. If a step doesn't say "optional," don't skip it.

---

## 1. What OmniShell actually is (in plain words)

OmniShell is a program you run from a **terminal** (a text-based window
where you type commands instead of clicking). You give it one sentence
describing a coding task ("add a login page to my app"), and it:

1. Breaks that task into a checklist of small steps (**planning**)
2. Works through the checklist, writing/editing code and testing each step
   (**execution**) — using cheap AI models for easy steps and stronger ones
   only for hard steps, to save you money
3. Saves its progress to files on your computer, so if it gets interrupted
   (runs out of budget, you close the terminal, anything) you just run it
   again and it picks up exactly where it stopped — it never starts over

You do not need to know how to code to install and run it. You do need to
be comfortable typing commands and pressing Enter.

---

## 2. Install the two things OmniShell needs

### 2a. Install Python

OmniShell is written in Python. You need version 3.10 or newer.

- **Windows**: go to https://www.python.org/downloads/ , click the big
  yellow "Download Python" button, run the installer. **Important:** on the
  first installer screen, check the box that says **"Add Python to PATH"**
  before clicking Install.
- **Mac**: go to https://www.python.org/downloads/ , download the macOS
  installer, run it, follow the prompts (defaults are fine).
- **Linux**: Python is usually already installed. Open a terminal and type
  `python3 --version` to check.

**Verify it worked:** open a terminal (Windows: search "Command Prompt" or
"PowerShell" in the Start menu; Mac: search "Terminal" in Spotlight; Linux:
your usual terminal app) and type:

```bash
python3 --version
```

You should see something like `Python 3.11.4`. If you get an error, restart
your computer and try again — the PATH change needs a restart to take effect
on some systems.

### 2b. Install Git

Git is the tool used to download ("clone") the OmniShell code from GitHub.

- **Windows/Mac**: download from https://git-scm.com/downloads and run the
  installer with default settings.
- **Linux**: `sudo apt install git` (Ubuntu/Debian) or your distro's
  equivalent.

**Verify it worked:**

```bash
git --version
```

---

## 3. Download OmniShell to your computer

In your terminal, decide where you want the project folder to live (your
Desktop is fine for now), then run:

```bash
cd Desktop
git clone https://github.com/Agrazel1459/OmniShell.git
cd OmniShell
```

What just happened: `cd Desktop` moved your terminal into the Desktop
folder. `git clone ...` downloaded the whole project into a new folder
called `OmniShell`. `cd OmniShell` moved your terminal inside that folder —
**every command from here on assumes you're standing inside this folder.**

---

## 4. Create an isolated Python environment (recommended, avoids conflicts)

This step keeps OmniShell's requirements separate from anything else on
your computer. It's optional but strongly recommended.

**Mac/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (Command Prompt):**
```bash
python -m venv .venv
.venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
```

You'll know it worked because your terminal prompt now starts with
`(.venv)`. **You'll need to run the "activate" command again every time you
open a new terminal window to work on OmniShell** — it doesn't stay on
permanently.

---

## 5. Install OmniShell

Still inside the `OmniShell` folder, run:

```bash
pip install -e .
```

This reads `pyproject.toml` and installs the `omnishell` command onto your
system (inside the environment from step 4, if you set one up).

**Check it worked:**

```bash
omnishell --help
```

You should see a usage message listing `plan`, `run`, and `status`. If you
get "command not found," see the Troubleshooting section at the bottom.

---

## 6. Get an API key (this is what actually powers the AI)

OmniShell doesn't include its own AI — it calls out to AI models through an
API key you provide, and it's built to work with **any OpenAI-compatible
provider**. The simplest option to start with is **OpenRouter**, because one
account gives you access to many different models (cheap and expensive) with
one key.

1. Go to https://openrouter.ai and sign up (free).
2. Go to your account's "Keys" page and create a new API key.
3. Copy it somewhere safe — you'll only see the full key once.
4. Add a small amount of credit to your account (a few dollars is plenty to
   start experimenting — OmniShell is specifically designed to route cheap
   tasks to cheap models to keep this low).

You do **not** need to use OpenRouter specifically — anything that speaks
the OpenAI chat-completions API works (a self-hosted model server, Ollama's
compatible mode, etc.), but OpenRouter is the easiest starting point.

### Give OmniShell the key

In your terminal (same window, still inside the `OmniShell` folder):

**Mac/Linux:**
```bash
export OPENROUTER_API_KEY=paste-your-key-here
```

**Windows (Command Prompt):**
```bash
set OPENROUTER_API_KEY=paste-your-key-here
```

**Windows (PowerShell):**
```bash
$env:OPENROUTER_API_KEY="paste-your-key-here"
```

⚠️ This only lasts for the current terminal window. If you close the
terminal, you'll need to set it again next time. (There are ways to make it
permanent — search "set environment variable permanently [your OS]" — but
start with the temporary version until you're comfortable.)

---

## 7. Set up which models to use

```bash
cp config/models.example.json models.json
```

(On Windows Command Prompt, use `copy` instead of `cp`.)

Open the new `models.json` file in any text editor (Notepad, TextEdit,
VS Code — whatever you have) and look at the three entries. Each one has a
`model_id` field — this is which specific AI model gets used for
easy/medium/hard tasks. The defaults are reasonable starting choices; you
can browse https://openrouter.ai/models to see other options and swap the
`model_id` values later once you're comfortable.

You don't need to change anything to get started — the example file works
as-is with your OpenRouter key.

---

## 8. Pick a project folder to work on

OmniShell edits and creates files **inside whatever folder you run it
from**. Don't run it directly inside the `OmniShell` project itself unless
you mean to modify OmniShell's own code — instead, `cd` into the project you
actually want help with, for example:

```bash
cd ~/Desktop/my-other-project
```

If you don't have a project yet and just want to try it out safely, make an
empty test folder first:

```bash
mkdir ~/Desktop/omnishell-test
cd ~/Desktop/omnishell-test
```

You'll need to tell OmniShell where to find `models.json` since it's sitting
in the `OmniShell` folder, not this one — see the commands below, which
include the `--models-config` flag for exactly this.

---

## 9. Run it

### Step A — Plan

Describe what you want done, in one sentence:

```bash
omnishell --models-config ~/Desktop/OmniShell/models.json plan "Create a simple Python script that prints the weather forecast for today given a city name"
```

(Replace the path after `--models-config` with wherever you put your
`models.json` from step 7, and replace the sentence in quotes with your own
task.)

This creates a `state` folder in your current directory containing
`objective.md` (your sentence) and `plan.json` (the checklist it came up
with). **Open `state/plan.json` in a text editor and read it before
continuing** — this is your chance to check the plan makes sense, delete a
step you don't want, or fix a step that looks wrong, before any code gets
written.

### Step B — Run

```bash
omnishell --models-config ~/Desktop/OmniShell/models.json run
```

This works through the checklist, writing files and testing each step. It
will print a summary when it stops — either because it finished everything,
hit a spending limit for this run, or got stuck on a step (see below).

**If it stops before finishing** (you'll see `budget` or `blocked` in the
output), just run the exact same command again. It picks up from where it
left off — it does not redo finished work or waste money re-thinking about
steps it already completed.

### Step C — Check progress anytime

```bash
omnishell --models-config ~/Desktop/OmniShell/models.json status
```

Shows every step and whether it's done, in progress, blocked, or not
started yet, plus your total token spend so far.

---

## 10. What "blocked" means and what to do about it

A step gets marked `blocked` after it's failed its check three times in a
row (even after trying a stronger AI model). This is OmniShell refusing to
keep spending your money on something that isn't working, rather than
looping forever.

To fix it:
1. Open `state/plan.json`, find the node with `"status": "blocked"`.
2. Read its `"notes"` field — it explains what went wrong.
3. Either fix the underlying issue yourself, simplify that step's
   description, or delete it from the plan and add a corrected version.
4. Change its `"status"` back to `"pending"` and run `omnishell run` again.

---

## 11. Everyday shortcut (optional, once you're comfortable)

Setting `--models-config` every time is tedious. If you'll be working from
the same project folder repeatedly, copy `models.json` directly into that
project folder instead of pointing at the OmniShell folder:

```bash
cp ~/Desktop/OmniShell/config/models.example.json ./models.json
```

Then edit your key into your shell environment (step 6) and just run:

```bash
omnishell plan "..."
omnishell run
omnishell status
```

without the `--models-config` flag — it defaults to `models.json` in your
current folder.

---

## 12. Troubleshooting

**"command not found: omnishell"**
Your terminal probably needs to be restarted, or step 4's environment
wasn't activated. Try opening a fresh terminal, re-running the `activate`
command from step 4, then `pip install -e .` again from inside the
`OmniShell` folder.

**"Missing API key: set env var OPENROUTER_API_KEY..."**
You closed and reopened your terminal since step 6. Environment variables
set with `export`/`set` only last for that terminal session — set it again.

**Nothing happens / it hangs for a long time on `run`**
Model calls can take a while, especially for harder steps. Give it a minute
before assuming it's stuck. If it's genuinely frozen, press `Ctrl+C` to stop
it — it's safe to do this, your progress up to the last completed step is
already saved.

**I want to start completely over on a project**
Delete the `state` folder inside that project's directory and run
`omnishell plan "..."` again.

**I want to see exactly what code it changed**
If your project folder is also a Git repository, run `git diff` after
`omnishell run` finishes to see every change it made, step by step.
