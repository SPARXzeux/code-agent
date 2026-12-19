# Example: Task tracker REST service
## Requirements
Implement a Python service to create, list, complete and delete tasks.
Use SQLite for persistence and validate task names. Return JSON errors and HTTP status codes.
## Components
- HTTP API layer validates requests.
- Task service handles CRUD operations.
- Repository persists tasks in SQLite.
## Test expectations
Verify creation, listing, completion, deletion, invalid names and unknown task IDs.
Provide a dependency manifest, README and executable tests.
