# Architecture Code Agent
**GitHub-ready development package — 19 December 2026**

An independent, simplified architecture-to-code agent inspired by the public coding-agent patterns described in the project brief. It uses **DeepSeek V4 Pro** exclusively via the official HTTPS Chat Completions API. No local weights, paid SDK, or Python runtime is needed on a target Windows machine after packaging.

## Choose how to run

| Mode | Command or file | API key needed? |
| --- | --- | --- |
| Desktop (source) | `python desktop.py` or `run_desktop.bat` | Yes |
| Local browser (source) | `python web.py` or `run_browser.bat` | Yes |
| Offline browser demo | Open `browser/index.html` in Chrome | No |
| Windows executable | Build via GitHub Actions or PowerShell | Yes for generation |

**GitHub upload:** See [docs/GITHUB_SETUP.md](docs/GITHUB_SETUP.md). The repository includes a CI workflow that tests the source and creates the standalone Windows executable on pushes to main/master and manual runs.

## Quick start (development)
Prerequisites: Python 3.11+; standard Tkinter installation for the desktop app; internet connection and a funded DeepSeek API key from https://platform.deepseek.com/.

```text
python desktop.py
```

1. Enter your DeepSeek API key (masked and not persisted).
2. Select Architecture_Documentation.md and Architecture_View.md.
3. Choose an output parent directory.
4. Click Generate project. The agent will preprocess, plan, write, inspect, validate and revise files.
5. Open output folder when the run finishes. Read run_report.json first.

The examples/ directory contains **synthetic demonstration inputs**, not the actual project specifications. Replace them with the required architectural files. A normal run makes paid API calls; actual cost varies with input size, output and number of rounds. Cancel stops after the current network call returns.

## Windows double-click executable (primary delivery target)
**Build on a Windows 64-bit machine** with Python 3.12 and internet access:
```powershell
powershell -ExecutionPolicy Bypass -File .\build_windows.ps1
```
This creates `dist\ArchitectureCodeAgent.exe` (PyInstaller one-file, windowed). Copy that file to a Windows 10/11 x64 target and double-click it. Python is required only on the build computer.

Alternatively, push the source including `.github/workflows/windows-build.yml` to your own GitHub repository; run the **Test and build Windows desktop** workflow and download its artifact. The build definition is provided but has not been executed in this Linux environment. The binary is not included in this source package; download it from Actions after the build succeeds.

## Browser fallback
```text
python web.py
```
The CLI starts a browser UI on a random 127.0.0.1 port; use the file selectors, masked API key and output path. The backend requires Python (or can be frozen separately on Windows). The server accepts only local connections and requires a per-session token for job operations. Do not expose it on a public network.

## Offline browser demonstration

Open `browser/index.html`; click Load example documents and Generate project. The demo uses fixed sample code and requires no key. Select a file to inspect its contents or download a ZIP. The tested demonstration output is included at `examples/tested-output.zip`. The optional hosted Worker adaptation is documented in [browser/README.md](browser/README.md).

## Output layout
```text
chosen-output/
  project-YYYYMMDD-HHMMSS-random/
    architecture_input.json
    run_report.json
    project/
      README.md
      requirements.txt / package.json / native manifest
      ... source directories and files ...
      tests/
      Dockerfile (only if appropriate)
```
Each run gets a distinct folder; previous projects and architecture source files are never intentionally changed. The project plan, validation results, usage totals and run outcome are recorded in the report. Review generated source before installing dependencies or executing it. Input text and source are retained in output; avoid submitting confidential material without authorization.

## Architecture
- `desktop.py`: desktop input controls, progress log, cancellation, open output directory.
- `web.py`: alternative local GUI sharing the same agent engine.
- `agent/core.py`: Markdown parsing, DeepSeek transport, tool schemas, safe workspace, agent loop and validation.
- `tests/test_agent.py`: standard library automated tests; simulated model interaction.
- `examples/`: sample architecture documentation and UML syntax.
- `build_windows.ps1`: Windows executable build.
- `.github/workflows/windows-build.yml`: reproducible CI build entry point.
- `RESEARCH.md`: reference analysis and implementation choices.

### Loop
Preprocess Markdown → send JSON and tool schemas to API → receive tool calls → execute validated local operations → return tool results → repeat until model ends after successful validation, failure, cancellation, or 32 model rounds.

## Test suite
```text
python -m unittest discover -s tests -v
```
For the JavaScript demo and generated-project integration tests (Node.js 18+ needed), run:

```text
python tests/test_browser_export.py
```

Tests do not incur API charges. They cover Markdown diagrams, safe paths, plan requirement, simulated generation and correction, bounded early termination, cancellation and run-folder isolation.

## Known limitations and next milestones
- The Linux development environment cannot produce or run a Windows-native PyInstaller build; build and launch smoke test are pending on Windows.
- No live paid DeepSeek request has been made with a real key. Mock tests test the loop, not model quality or current account access.
- The agent validates project structure and Python/JSON syntax, not runtime behavior or UML semantic equivalence. Generated test cases are not executed automatically; other language syntax checks are not implemented yet.
- Arbitrary shell commands are intentionally unavailable, reducing the risk of generated code execution. Adding restricted sandboxed test execution is a possible future extension.
- Context accumulates across turns; bounded rounds and input/write limits provide simple safeguards but do not constitute a precise cost cap.
- UML syntax is retained and supplied to the model, not compiled into a formal UML graph.
- The application is not digitally signed. Windows may display a SmartScreen warning for unsigned builds.
