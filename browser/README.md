# Browser interfaces

- **index.html** is the standalone, offline demo. Double-click it or serve it statically. Select **Load example documents**, then **Generate project**. Its sample task-tracker code is fixed and does not make paid API calls. Download the resulting ZIP.
- **Live local browser:** use `python web.py` from the repository root. This uses the actual Python agent and DeepSeek V4 Pro.
- **hosted-worker.mjs** is the experimental Cloudflare Worker-style hosted adaptation of the browser agent. It hosts the modern UI and performs same-origin DeepSeek requests. It expects a trusted host to provide the authenticated-user header; do not deploy it publicly without a proper authentication boundary. No private Site ID, secrets, or environment-specific deployment configuration is included. Its online deployment has not been verified.

GitHub Pages can serve only the offline `index.html` demo. It cannot run the Python backend or the Worker API by itself. The local desktop and browser implementations are the main deliverables.
