# TheLib 1.0.5 user guide

Use this guide to explore the built-in features, start TheLib quietly, look up a stopping code, or find out why a feature didn't load.

[Built-in features](#built-in-features) · [Quiet mode](#quiet-mode) · [Exit codes](#exit-codes) · [Optional modules](#optional-modules) · [Repair an installation](#repair-an-installation) · [Manual crash](#manual-crash) · [Diagnostics](#diagnostics)

## Built-in features

A successful `import thelib` loads the exception helpers and the required `thelib.core` module. It also makes `thelib.core.TempDir` available as `thelib.TempDir`. You can use everything in this section without calling `load_optional()`.

| What you want to do | What to use |
| --- | --- |
| Create a folder for temporary work | `thelib.TempDir(path)` |
| Open a file inside that folder | Call the folder object, for example `folder("notes.txt", "w")` |
| Catch folder or file setup errors | `thelib.core.TempError` |
| Style terminal output | `thelib.core.Colors` |
| Inspect recorded exceptions | `thelib.Exceptions` |
| Show the version, loaded modules and interaction settings | `thelib.info()` |
| Clear the terminal screen | `thelib.clear()` |

### Create, read and clean up a temporary file

This example creates a new folder in your current directory, writes a message and reads it back. The random suffix keeps each run separate. You should see `Hello from TheLib!`.

```python
from uuid import uuid4

import thelib

folder = thelib.TempDir(f"thelib-demo-{uuid4().hex}")
try:
    with folder("notes.txt", "w") as file:
        file.write("Hello from TheLib!")

    with folder("notes.txt", "r") as file:
        print(file.read())
finally:
    folder.delete()
```

**Only call `folder.delete()` on a directory whose entire contents you can discard.** It removes the folder and everything inside it, including files you didn't create through TheLib. The example creates the directory before entering the cleanup block, so a failed creation won't trigger deletion.

- `folder.path` gives you the directory as a Python `Path`. By default, creation fails if the directory already exists. Use `exist_ok=True` only when you intend to reuse a folder.
- `hidden=True` requests a hidden directory on Windows. Leave it off on other systems.
- Calling `folder(...)` returns a `thelib.core.Tempfile` object and creates the file if missing, even in read mode. The default mode is `"r+"`. Opening in `"w"` clears existing content.
- A `with` block closes the file. To remove just one file, keep its wrapper with `note = folder("notes.txt")` and call `note.delete()` after closing it.
- If you get `TempError`, check write permissions, whether the folder already exists, and whether the filename stays inside it. Create any nested parent folders first. On Windows, close open files before deleting the directory.

A `TempError` while using a folder is different from startup code `101000`. That code means TheLib couldn't register the feature during import.

### Style terminal messages

```python
from thelib.core import Colors

print(f"{Colors.BOLD}{Colors.GREEN}Ready{Colors.RESET}")
```

Use `RESET` to end the styling. If your console displays escape characters, use plain text instead.

### Check recorded exceptions

```python
import thelib

errors = thelib.Exceptions
print("Recorded exceptions:", errors.count_exceptions())
latest = errors.last_exception()
if latest is not None:
    print("Most recent:", type(latest).__name__)
```

These helpers track TheLib's `ManageableException` instances in the current process. Use `errors.get_exception(uuid)` to look up a known ID. To save a report, call `errors.export_logs("exceptions.json")`. Choose a new filename to avoid overwriting an existing file and review the contents before sharing. For optional import failures, check `thelib.error_log` separately.

## Quiet mode

For scripts, tests and unattended jobs, put this at the top of your entry script **before anything imports TheLib**.

```python
import os

os.environ["THELIB_QUIET"] = "2"

import thelib
```

| THELIB_QUIET | Startup banner | Waits for Enter on a fatal error | Optional loader progress and pauses |
| --- | --- | --- | --- |
| Unset or `"0"` | Shown | Yes | On |
| `"1"` | Hidden | Yes | On |
| `"2"` | Hidden | No | Off |

In PowerShell, you can set the level for the current terminal instead of editing your script.

```powershell
$env:THELIB_QUIET = "2"
python -c "import thelib; print(thelib.__version__)"
```

To restore the default for new Python processes started from that terminal, run `Remove-Item Env:THELIB_QUIET -ErrorAction SilentlyContinue`. Restart an existing Python session or notebook kernel after changing startup settings.

**Why do I still see text?** Level 2 disables the main banner and automatic loader prompts. Fatal errors still print and can clear the terminal. The message may say “press enter” even when the loader skips the wait. Calling `thelib.pause()` directly still asks for input. In 1.0.5, `Module_Maker` prints its own banner.

If you need to hide that banner, limit the redirection to the load call. This captures all standard output during the call, so use it in single-threaded startup code. Errors written to standard error remain visible.

```python
from contextlib import redirect_stdout
from io import StringIO

with redirect_stdout(StringIO()):
    thelib.load_optional("Module_Maker")

for code, error in thelib.error_log:
    print(code, error)
```

After import, `thelib.ASK(False)` disables loader interaction and `thelib.ASK(True)` turns it back on. Neither changes what already happened during startup.

## Exit codes

Read the **stopping code** or **CODE** printed by TheLib. A shell can shorten a process exit status. If import failed, use the table directly. The Python resolver requires a successful import.

### Startup and command-line codes

| Code | Meaning | What to do |
| --- | --- | --- |
| `0` | Normal exit | No action needed. |
| `1` | Unspecified error | Read the preceding message. For the CLI, remove extra arguments or supply the missing code after `--exec`. |
| `2` | Unknown command-line option | Run `python -m thelib --commands` and check the spelling. This code belongs to the CLI and the Python resolver reports it as unknown. |
| `101000` | TheLib couldn't register the required `TempDir` feature | Check the traceback. Verify that the package and its core module came from the same installation. Repair the installation if files are missing or mismatched. |
| `404000` | The required module `thelib.core` failed to load | Read the last traceback line for the underlying error. Try the import outside the packaged app. If only the executable fails, check the packaging steps below. |
| `700000` | The manual crash test is enabled | Remove `THELIB_CRASH` or set it to `"0"` before import. See [Manual crash](#manual-crash). |

### Optional module codes

These codes appear in `thelib.error_log`. The loader continues after a failed optional import. If your program depends on that module, check the log before using it.

| Code | Module | First check |
| --- | --- | --- |
| `405000` | `thelib.Shufler` | Use the exact spelling `Shufler` with one “f”. |
| `405001` | `thelib.compressing` | Try `python -c "import thelib.compressing"` to see the underlying error. |
| `405002` | `thelib.Terminal_maker` | Check the capital T and lowercase m, then try importing it directly. |
| `405003` | `thelib.hasher` | If the traceback names `_encodings`, check that the hasher package includes that file. |
| `405004` | `thelib.Module_Maker` | Check both capital Ms. If the import works in Python, verify the packaged app includes the module. |

### Unregistered and unknown codes

| Code | Meaning | What to do |
| --- | --- | --- |
| `-101000` | Unregistered feature | Check the feature name against `thelib.Config.Feateures` (spelled this way in 1.0.5). |
| `-404000` | Unregistered core module | Check the full module name against `thelib.Config.all`. |
| `-405000` | Unregistered optional module | Check `thelib.Config.__optional__` for the supported names. |

Keep the minus sign. For example, `-404000` means the name wasn't found in the registry, while `404000` identifies the first registered core module. The optional loader skips unknown names before generating a code, so a typo can leave the log empty.

The last three digits of a positive grouped code are the position in that version's registry, starting at `000`. If a code isn't listed, check the exact version and copy the full error message. Applications can also supply their own codes.

## Optional modules

Load only what you use. Calling `thelib.load_optional()` without arguments tries every registered optional module.

```python
import thelib

print(thelib.Config.__optional__)
thelib.load_optional("hasher")

for code, error in thelib.error_log:
    print(code, thelib.resolve_exit_code(code, detailed=True))
    print(type(error).__name__, error)
```

Check the log in the **same Python process** that loaded the module. A new terminal command starts a fresh log. For a full traceback, import the failing module directly, for example `python -c "import thelib.hasher"`.

## Repair an installation

1. **Check the interpreter.** Activate your project's virtual environment. Run the following in the same terminal you use to launch your program.

   ```powershell
   python -c "import sys; print(sys.executable); print(sys.version)"
   python -m pip show thelib
   python -m pip check
   ```

2. **Read the last traceback line.** For `ModuleNotFoundError`, check the exact missing name. It may be a dependency. If the traceback points to a local `thelib.py` that shadows the installed package, rename that local file. For a syntax error in the 1.0.5 resolver's f-string, use Python 3.12 or newer.
3. **Repair from the original source.** For a local checkout, run `python -m pip install -e .` in the folder containing `pyproject.toml`. For a wheel, reinstall the same trusted wheel with `python -m pip install --force-reinstall "path/to/your.whl"`, replacing the example path. Reinstalling won't fix an error in the source itself.
4. **If only a PyInstaller build fails**, add `--collect-all thelib` to your build command and rebuild. For example, replace `main.py` with your entry script.

   ```powershell
   python -m PyInstaller --collect-all thelib main.py
   ```

5. **Verify the result.** Run `python -c "import thelib; print(thelib.__version__, thelib.__file__)"`. Confirm that the path points to the copy you intended to use. Retry the feature that failed.

## Manual crash

Code `700000` means a diagnostic switch stopped startup before core loading. **Any value except the exact string `"0"` triggers it**, including `"false"` and `"off"`. An unset variable is safe.

In PowerShell, run these commands in the terminal where you launch the project.

```powershell
Remove-Item Env:THELIB_CRASH -ErrorAction SilentlyContinue
python -c "import thelib; print('TheLib loaded successfully')"
```

Alternatively, place `os.environ["THELIB_CRASH"] = "0"` after `import os` and before importing TheLib. If the setting returns, check your editor's run configuration, startup scripts and Windows user environment variables. Restart the editor after fixing the setting. Quiet mode alone won't disable a manual crash.

## Diagnostics

| Goal | Command |
| --- | --- |
| List CLI options | `python -m thelib --commands` |
| Show the version | `python -m thelib --version` |
| Inspect loaded modules and settings | `python -m thelib --info` |
| Look up a code after a successful import | `python -c "import thelib; print(thelib.resolve_exit_code(404000, detailed=True))"` |

### Keep a host application running

Catch `SystemExit` around the import if your application can run without TheLib. A regular `except Exception` won't catch it. Avoid using TheLib after a failed import.

```python
import os

os.environ["THELIB_QUIET"] = "2"

try:
    import thelib
except SystemExit as exc:
    print(f"TheLib startup stopped with code {exc.code}")
else:
    thelib.info()
```

To test the fatal handler in a separate process, run the following command. It intentionally fails with code `700000` and leaves your terminal's environment unchanged.

```powershell
python -c "import os; os.environ.update(THELIB_CRASH='1', THELIB_QUIET='2'); import thelib"
```

If you need help, include the full printed code, the last traceback lines, your Python and TheLib versions, and whether you ran Python directly or launched a packaged executable. Remove private paths and secrets before sharing logs.

