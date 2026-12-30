Architecture: Next.js (3000) calls FastAPI (8000), which uses PostgreSQL and calls the inference service (8001). Explain that the analysis runs in the background, so the page asks for the status every 2 seconds.
Database: paste this diagram, which GitHub draws automatically. Compare it with models.py first, because I based it on the plan:
markdown
```mermaid
erDiagram
  users ||--o{ files : uploads
  files ||--o{ analysis_tasks : has
  model_versions |o--o{ analysis_tasks : used_by
  analysis_tasks ||--o{ frame_scores : contains
  users { int id PK
    string email
    string password_hash }
  files { int id PK
    int user_id FK
    string original_name
    string kind }
  model_versions { int id PK
    string name
    float auc }
  analysis_tasks { int id PK
    int file_id FK
    int model_version_id FK
    string status
    string verdict
    float confidence }
  frame_scores { int id PK
    int task_id FK
    int frame_index
    float score
    float timestamp_s }
```
API:
Method	Address	Purpose	Login
POST	/api/auth/register	Create an account	No
POST	/api/auth/login	Get a token	No
POST	/api/analyses	Upload a file	Yes
GET	/api/analyses	List your analyses	Yes
GET	/api/analyses/{id}	Get one result	Yes
GET	/health	Check the API	No
Running and testing:  python -m pytest -q.