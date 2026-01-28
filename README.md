<<<<<<< HEAD
# Operations CRM Backend

A minimal, well-architected backend system for an Operations CRM that manages organizations, users with roles, tasks/tickets, and activity tracking.

## 🎯 Features

### Core Functionality
- **Organization Management**: Create and manage organizations
- **User Management**: Role-based users (Admin, Manager, Operator)
- **Task/Ticket System**: Create, assign, and track tasks
- **Activity Logging**: Automatic tracking of all system actions
- **Role-Based Access Control**: Clean, extendable permission system

### Access Control Matrix

| Role     | Create Tasks | Assign Tasks | View All Tasks | Update Own Tasks | Update Any Task |
|----------|--------------|--------------|----------------|------------------|-----------------|
| Admin    | ✅           | ✅           | ✅             | ✅               | ✅              |
| Manager  | ✅           | ✅           | ✅             | ✅               | ✅              |
| Operator | ❌           | ❌           | ✅             | ✅               | ❌              |

## 🏗️ Architecture

### Project Structure
```
ops-crm/
├── app/
│   ├── api/                    # API endpoints
│   │   ├── organizations.py    # Organization endpoints
│   │   ├── users.py            # User endpoints
│   │   ├── tasks.py            # Task endpoints
│   │   └── activity_logs.py    # Activity log endpoints
│   ├── core/                   # Core functionality
│   │   ├── config.py           # Configuration
│   │   ├── database.py         # Database connection
│   │   └── auth.py             # Access control logic
│   ├── models/                 # SQLAlchemy models
│   │   └── models.py           # Database models
│   ├── schemas/                # Pydantic schemas
│   │   └── schemas.py          # Request/response schemas
│   └── services/               # Business logic
│       ├── organization_service.py
│       ├── user_service.py
│       ├── task_service.py
│       └── activity_log_service.py
├── main.py                     # FastAPI application
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
└── README.md
```

### Design Principles
- **Separation of Concerns**: Clear boundaries between API, business logic, and data layers
- **Service Layer Pattern**: Business logic isolated in reusable services
- **Dependency Injection**: FastAPI's dependency system for clean, testable code
- **Type Safety**: Pydantic schemas for validation and SQLAlchemy for ORM
- **Activity Tracking**: Every meaningful action logged automatically

## 🚀 Setup Instructions

### Prerequisites
- Python 3.10+
- SQLite (included) or PostgreSQL (optional)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd ops-crm
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env if needed (SQLite is configured by default)
```

5. **Run the application**
```bash
uvicorn main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## 📚 API Documentation

### Authentication
All endpoints (except organization and user creation) require an `X-User-ID` header for authentication.

```bash
curl -H "X-User-ID: 1" http://localhost:8000/api/v1/tasks
```

### Endpoints

#### Organizations

**Create Organization**
```bash
POST /api/v1/organizations
Content-Type: application/json

{
  "name": "Acme Corp"
}
```

**Get Organization**
```bash
GET /api/v1/organizations/{organization_id}
```

#### Users

**Create User**
```bash
POST /api/v1/users
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "role": "manager",
  "organization_id": 1
}
```

**Get User**
```bash
GET /api/v1/users/{user_id}
```

#### Tasks

**Create Task** (Manager/Admin only)
```bash
POST /api/v1/tasks
X-User-ID: 1
Content-Type: application/json

{
  "title": "Fix critical bug",
  "description": "Bug in payment processing",
  "organization_id": 1
}
```

**Assign Task** (Manager/Admin only)
```bash
POST /api/v1/tasks/{task_id}/assign
X-User-ID: 1
Content-Type: application/json

{
  "user_id": 2
}
```

**Update Task Status**
```bash
PATCH /api/v1/tasks/{task_id}/status
X-User-ID: 2
Content-Type: application/json

{
  "status": "in_progress"
}
```

**Get All Tasks**
```bash
GET /api/v1/tasks?organization_id=1&status=open&assigned_to=2
X-User-ID: 1
```

**Get Task by ID**
```bash
GET /api/v1/tasks/{task_id}
X-User-ID: 1
```

#### Activity Logs

**Get Activity Logs**
```bash
GET /api/v1/activity-logs?organization_id=1&limit=50&offset=0
X-User-ID: 1
```

## 🧪 Testing the System

### Quick Start Test Flow

```bash
# 1. Create an organization
curl -X POST http://localhost:8000/api/v1/organizations \
  -H "Content-Type: application/json" \
  -d '{"name": "Tech Startup"}'

# 2. Create an admin user
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Admin",
    "email": "alice@example.com",
    "role": "admin",
    "organization_id": 1
  }'

# 3. Create a manager
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Bob Manager",
    "email": "bob@example.com",
    "role": "manager",
    "organization_id": 1
  }'

# 4. Create an operator
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Charlie Operator",
    "email": "charlie@example.com",
    "role": "operator",
    "organization_id": 1
  }'

# 5. Create a task (as manager)
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -H "X-User-ID: 2" \
  -d '{
    "title": "Implement new feature",
    "description": "Add user authentication",
    "organization_id": 1
  }'

# 6. Assign task to operator
curl -X POST http://localhost:8000/api/v1/tasks/1/assign \
  -H "Content-Type: application/json" \
  -H "X-User-ID: 2" \
  -d '{"user_id": 3}'

# 7. Update task status (as operator)
curl -X PATCH http://localhost:8000/api/v1/tasks/1/status \
  -H "Content-Type: application/json" \
  -H "X-User-ID: 3" \
  -d '{"status": "in_progress"}'

# 8. View activity logs
curl -X GET "http://localhost:8000/api/v1/activity-logs?organization_id=1" \
  -H "X-User-ID: 1"

# 9. Get all tasks
curl -X GET "http://localhost:8000/api/v1/tasks?organization_id=1" \
  -H "X-User-ID: 1"
```

## 🛠️ Database

### Models

**Organization**
- id (Primary Key)
- name (Unique)
- created_at

**User**
- id (Primary Key)
- name
- email (Unique)
- role (admin, manager, operator)
- organization_id (Foreign Key)
- created_at

**Task**
- id (Primary Key)
- title
- description
- status (open, in_progress, completed)
- assigned_to (Foreign Key to User)
- organization_id (Foreign Key)
- created_at
- updated_at

**ActivityLog**
- id (Primary Key)
- entity_type (task, user, organization)
- entity_id
- action
- organization_id (Foreign Key)
- performed_by (Foreign Key to User)
- timestamp
- details

### Using PostgreSQL (Optional)

To use PostgreSQL instead of SQLite:

1. Install PostgreSQL
2. Create a database: `createdb ops_crm`
3. Update `.env`:
```
DATABASE_URL=postgresql://username:password@localhost:5432/ops_crm
```

## 📝 Assumptions Made

1. **Authentication**: Mock authentication using `X-User-ID` header is sufficient for evaluation. In production, this would be replaced with JWT or session-based auth.

2. **User Creation**: Initial users can be created without authentication to bootstrap the system. In production, only admins would create users.

3. **Organization Isolation**: Users and tasks are strictly isolated by organization. Cross-organization access is not permitted.

4. **Activity Logging**: All significant actions are logged automatically. Logs are append-only and cannot be modified.

5. **Task Assignment**: Tasks can only be assigned to users within the same organization.

6. **Operator Permissions**: Operators can view all tasks in their organization but can only update tasks assigned to them. This is a reasonable middle ground for real-world use.

## ⚖️ Trade-offs

### Chose to Include
- **Service Layer**: Adds a layer of abstraction but makes business logic reusable and testable
- **Activity Logging**: Automatic tracking adds overhead but provides valuable audit trail
- **Pydantic Validation**: Extra validation layer but ensures data integrity
- **Type Hints**: More verbose but significantly improves code quality and IDE support

### Chose to Exclude
- **Alembic Migrations**: Used `create_all()` for simplicity. Alembic would be essential for production.
- **Unit Tests**: Focused on clean architecture that's easily testable rather than actual tests
- **Pagination Helpers**: Implemented basic offset/limit but no cursor-based pagination
- **Soft Deletes**: Hard deletes with cascade for simplicity
- **API Versioning**: Single version (/api/v1/) with room for future versions

### Database Choice
- **SQLite** for easy setup and evaluation
- Designed to work seamlessly with PostgreSQL (just change connection string)
- Used SQLAlchemy ORM for database portability

## 🚀 What I Would Improve with More Time

### High Priority
1. **Alembic Migrations**: Proper database migration management
2. **Comprehensive Testing**: Unit tests, integration tests, and E2E tests
3. **JWT Authentication**: Real authentication with token-based auth
4. **API Rate Limiting**: Protect against abuse
5. **Error Standardization**: Consistent error response format across all endpoints
6. **Logging Framework**: Structured logging with proper levels and rotation

### Medium Priority
7. **Pagination Helper**: Reusable pagination utility with cursor support
8. **Filtering/Sorting**: Advanced query parameters for list endpoints
9. **Caching Layer**: Redis for frequently accessed data
10. **Background Tasks**: Celery for async operations (notifications, etc.)
11. **Webhook System**: Notify external systems of events
12. **Bulk Operations**: Endpoints for batch creates/updates

### Nice to Have
13. **GraphQL API**: Alternative to REST for complex queries
14. **Real-time Updates**: WebSocket support for live updates
15. **Audit Log Export**: Export logs to CSV/PDF
16. **Task Comments**: Discussion threads on tasks
17. **File Attachments**: Upload files to tasks
18. **Email Notifications**: Alert users of assignments and updates
19. **Dashboard Analytics**: Aggregated statistics and metrics
20. **Docker Compose**: Multi-container setup with PostgreSQL

### Bonus Feature Ideas
- **AI Task Suggestions**: LLM-powered next action recommendations based on task history
- **Smart Assignment**: Auto-assign tasks based on workload and skills
- **Task Templates**: Pre-defined task structures for common workflows
- **SLA Tracking**: Monitor and alert on task completion times

## 🏛️ Scaling Considerations

### Application Layer
- **Horizontal Scaling**: Stateless API design allows running multiple instances behind a load balancer
- **Connection Pooling**: SQLAlchemy pools already configured, would tune for production
- **Caching Strategy**: Add Redis for session data, frequently accessed entities
- **Background Processing**: Move heavy operations (notifications, reports) to Celery workers

### Database Layer
- **Read Replicas**: Separate read and write operations for better performance
- **Partitioning**: Partition activity_logs by timestamp for better query performance
- **Indexing Strategy**: Add composite indexes on common query patterns
- **Archival**: Move old activity logs to cold storage

### Infrastructure
- **Container Orchestration**: Kubernetes for deployment, scaling, and management
- **API Gateway**: Kong or similar for rate limiting, authentication, routing
- **Monitoring**: Prometheus + Grafana for metrics, ELK stack for logs
- **CDN**: CloudFront for static assets

### Security
- **WAF**: Web Application Firewall for DDoS and injection protection
- **Secrets Management**: Vault or AWS Secrets Manager
- **Audit Compliance**: SOC 2, GDPR compliance features

## 🧰 Technology Stack

- **Framework**: FastAPI 0.109.0
- **ORM**: SQLAlchemy 2.0.25
- **Database**: SQLite (development) / PostgreSQL (production)
- **Validation**: Pydantic 2.5.3
- **Server**: Uvicorn 0.27.0

## 📄 License

This is a technical evaluation project.

## 👤 Author

Built with focus on clean architecture, best practices, and production-ready patterns.

