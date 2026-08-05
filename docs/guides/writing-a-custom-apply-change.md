# Writing a custom apply_change callback

The CLI's default `_apply_change` (in `omnishell/cli.py`) expects model
output to start with `# path: <file>`. For real diff-based editing of
existing files, import the executor directly instead of going through the CLI:

```python
from omnishell.state import StateDir
from omnishell.models import ModelRegistry
from omnishell.executor import run_burst

def my_apply_change(node, model_output):
    ...  # apply a real unified diff, call your own patch tool, etc.

state = StateDir("state")
registry = ModelRegistry.from_file("models.json")
run_burst(state, registry, apply_change=my_apply_change)
```
