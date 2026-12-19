# Architecture views
## Component diagram
```mermaid
flowchart LR
Client --> API
API --> Service
Service --> Repository
Repository --> SQLite
```
## Class diagram
```plantuml
@startuml
class Task {
  id: int
  title: str
  completed: bool
}
class TaskService
class TaskRepository
TaskService --> TaskRepository
TaskRepository --> Task
@enduml
```
## Sequence
```mermaid
sequenceDiagram
Client->>API: POST /tasks
API->>Service: create(title)
Service->>Repository: insert(task)
Repository-->>Service: task
Service-->>API: task
API-->>Client: 201 JSON
```
