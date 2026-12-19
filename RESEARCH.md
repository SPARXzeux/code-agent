# Reference study and engineering analysis
Date: 19 December 2026

## Brief decomposition
The required deliverable is a simplified coding agent with a portable Windows GUI, not a recreation of Claude Code. It consumes two architecture Markdown documents, uses DeepSeek V4 Pro through the official API, and generates the software project with its dependencies, documentation and tests. A local browser UI is explicitly allowed only as a fallback; the intended delivery remains an executable.

## Public reference analysis
| Reference | Mechanism reviewed | Design adaptation |
|---|---|---|
| [UltraWorkers/claw-code](https://github.com/ultraworkers/claw-code) | Its public README describes a Rust agent harness, file context, provider configuration and health checks. It calls the repository an exhibit rather than recommending it as a production product. | Separate the provider from orchestration and keep explicit run status and verification records. No upstream code copied. |
| [Windy3f3f3f3f/how-claude-code-works](https://github.com/Windy3f3f3f3f/how-claude-code-works/blob/main/README_EN.md) | Educational architecture analysis: iterative query loop, tool dispatch, file manipulation, context management, recovery and permission boundaries. It disclaims official accuracy. | Implement a small think/act/observe loop using a typed tool catalog, plan, file tools, bounded iteration and validation feedback. Do not reproduce proprietary internals. |
| [Anthropic/claude-code](https://github.com/anthropics/claude-code) | Official public repository describes a coding tool that understands a codebase and executes multi-step development tasks; repository contains public commands, examples and plugins. Its presence does not establish that proprietary internals are open source. | Use original source and desktop UI tailored to the architecture inputs, without copying the product appearance, source or branding. |
| [DeepSeek Models & Pricing](https://api-docs.deepseek.com/quick_start/pricing/) and [Tool Calls](https://api-docs.deepseek.com/guides/tool_calls/) | Official documentation confirms model ID deepseek-v4-pro, OpenAI-format endpoint and function tooling. | Use direct HTTPS to https://api.deepseek.com/chat/completions; disable thinking mode for a simpler compatible tool loop, preserve assistant/tool messages, handle API errors. |

This review covers public documentation and repository descriptions, not an audit of every source module.

## Component diagram
```mermaid
flowchart TD
    A[Desktop GUI / local browser] --> B[Markdown preprocessor]
    B --> C[Structured architecture JSON]
    C --> D[Agent orchestrator]
    D <--> E[Official DeepSeek V4 Pro API]
    D <--> F[Typed tool dispatcher]
    F --> G[Isolated run directory]
    F --> H[Static validator]
    H --> D
    D --> I[Run report and generated project]
```

## Engineering choices and rationale
Python standard library and Tkinter minimize development dependencies. PyInstaller includes the Python runtime in a Windows executable. Browser fallback shares logic instead of duplicating generation. Model output can only create/read text files in the newly created project folder; no shell command runs automatically. Workspace paths reject traversal, Windows device names, links and absolute locations. Input size, file size, file count and iteration limits constrain accidental runaway work.

## Acceptance checklist
- [x] Public reference study and implementation design
- [x] Both Markdown inputs and JSON preprocessing
- [x] Official DeepSeek V4 Pro API adapter
- [x] Tool-assisted planning, generation and static corrective loop
- [x] Desktop GUI source and packaging script
- [x] Local browser fallback source
- [x] Automated offline core tests
- [ ] Live API smoke with funded key
- [ ] Actual user architecture input trial
- [ ] Build and smoke-test executable on Windows 10/11 x64 without Python
- [ ] Review generated test suite and execute in a disposable environment

## Proposed acceptance demo
Use the two actual input documents, configure the key, choose an empty output parent, run generation, inspect the run report and file tree, then execute the generated project tests in an appropriate clean environment. Repeat with deliberately invalid input, invalid key, cancellation and network disruption. Record the exact Windows version, binary checksum, model ID and generated test results.
