# LMS API - Learning Management System

A professional FastAPI-based Learning Management System with AI-driven learning tools, comprehensive analytics, and multi-user role support.

## Features

### 🎓 Learner Portal
- View learning dashboard with course progress
- Access assigned courses with detailed structure
- Interactive AI-powered chat sessions
- Quiz generation and submission
- Remedial plan management
- Retention score tracking

### 👨‍💼 Admin Portal
- Organization-wide analytics and KPIs
- Question bank management with AI generation
- Bloom taxonomy configuration
- Business rules management
- Content maturity analysis
- Document indexing and search space management

### 👥 Manager Portal
- Team performance overview
- Risk analysis and retention tracking
- Team-wide analytics with 6-week trends
- Bloom accuracy metrics

### 🔐 Authentication & Security
- JWT-based token authentication
- SSO/SAML support
- Role-based access control (RBAC)
- Password hashing with bcrypt

## Project Structure

```
lms/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── core/
│   │   ├── config.py          # Configuration settings
│   │   ├── security.py        # Authentication & security utilities
│   │   └── __init__.py
│   ├── db/
│   │   ├── database.py        # Database connection setup
│   │   ├── base.py            # SQLAlchemy base
│   │   └── __init__.py
│   ├── models/
│   │   ├── user.py            # User models
│   │   ├── course.py          # Course-related models
│   │   ├── quiz.py            # Quiz and assessment models
│   │   ├── ai.py              # AI conversation models
│   │   ├── scores.py          # Analytics and scoring models
│   │   └── __init__.py
│   ├── schemas/
│   │   ├── user.py            # User request/response schemas
│   │   ├── course.py          # Course schemas
│   │   ├── quiz.py            # Quiz schemas
│   │   ├── ai.py              # AI schemas
│   │   ├── admin.py           # Admin schemas
│   │   └── __init__.py
│   └── routes/
│       ├── auth.py            # Authentication routes
│       ├── learner.py         # Learner portal routes
│       ├── admin.py           # Admin portal routes
│       ├── manager.py         # Manager portal routes
│       ├── internal.py        # Internal API routes
│       └── __init__.py
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
├── schema.sql                # Database schema definition
├── docker-compose.yml        # Docker Compose configuration
├── Dockerfile               # Docker build configuration
└── README.md               # This file
```

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 12+
- Docker & Docker Compose (for containerized setup)

### Local Development Setup

1. **Clone the repository**
```bash
git clone <repo-url>
cd lms
```

2. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Setup environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Initialize the database**
```bash
# Option 1: Using Docker Compose
docker-compose up -d postgres

# Option 2: Using existing PostgreSQL installation
psql -U postgres -d lms_db -f schema.sql
```

6. **Run the API**
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### Docker Setup

1. **Build and run with Docker Compose**
```bash
docker-compose up --build
```

2. **Access the API**
- API: `http://localhost:8000`
- API Docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token
- `POST /auth/sso` - SSO/SAML authentication

### Learner Portal
- `GET /learner/dashboard` - Get learning dashboard
- `GET /learner/courses` - List assigned courses
- `GET /learner/courses/{course_id}` - Get course details
- `GET /learner/ai/conversations` - List chat sessions
- `GET /learner/remedial` - Get remedial plans
- `GET /learner/retention` - Get retention data
- `POST /learner/ai/conversations` - Create new chat session
- `POST /learner/ai/conversations/{id}/messages` - Add message
- `POST /learner/quiz/generate` - Generate quiz
- `POST /learner/quiz/{id}/submit` - Submit quiz
- `POST /learner/summary/generate` - Generate course summary

### Admin Portal
- `GET /admin/dashboard` - Get admin dashboard with KPIs
- `GET /admin/questions` - List questions
- `GET /admin/analytics/weakness` - Analyze performance trends
- `GET /admin/analytics/content-maturity` - Evaluate course quality
- `GET /admin/search-spaces` - List AI indexing status
- `GET /admin/config/bloom` - Get Bloom configuration
- `GET /admin/config/rules` - Get business rules
- `POST /admin/questions/generate` - Generate AI questions
- `PATCH /admin/questions/{id}` - Update question
- `POST /admin/questions/bulk-approve` - Bulk approve questions
- `POST /admin/search-spaces/{id}/reindex` - Reindex documents
- `PUT /admin/config/bloom/{id}` - Update Bloom config
- `PATCH /admin/config/rules/{id}` - Update business rule

### Manager Portal
- `GET /manager/team/overview` - Get team overview
- `GET /manager/team/risk` - Get risk analysis
- `GET /manager/team/analytics` - Get team analytics

### Internal APIs
- `POST /internal/ai/retention-scores` - UPSERT retention scores
- `POST /internal/ai/attempt-details` - Insert attempt details
- `POST /internal/nifi/sync-complete` - Log sync completion

## Database Schema

The database includes the following main entities:

- **Users**: User accounts with roles (learner, admin, manager, instructor)
- **Courses**: Course definitions with chapters and topics
- **Questions**: Question bank with options and approval status
- **Quizzes**: Quiz sessions and user attempt details
- **AI Conversations**: Chat history between learners and AI
- **Retention Scores**: Historical retention metrics
- **Bloom Config**: Bloom taxonomy configuration
- **Business Rules**: System-wide business logic configuration
- **Sync Registry**: Data synchronization tracking

See `schema.sql` for detailed schema definition.

## Authentication

The API uses JWT (JSON Web Tokens) for authentication:

1. **Register & Login**
```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","username":"user","full_name":"John Doe","password":"securepass"}'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"securepass"}'
```

2. **Use Token**
```bash
curl -X GET http://localhost:8000/learner/dashboard \
  -H "Authorization: Bearer <your-jwt-token>"
```

## Configuration

Edit `.env` file to configure:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/lms_db
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=True
```

## API Documentation

Once the server is running, visit:

- **Swagger UI** (interactive docs): `http://localhost:8000/docs`
- **ReDoc** (alternative docs): `http://localhost:8000/redoc`
- **OpenAPI schema**: `http://localhost:8000/openapi.json`

## Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Code Style
```bash
# Install formatting tools
pip install black flake8 isort

# Format code
black app/
isort app/

# Check style
flake8 app/
```

## Production Deployment

1. **Update environment variables**
   - Set `DEBUG=False`
   - Use a strong `SECRET_KEY`
   - Set proper `DATABASE_URL`

2. **Use a production ASGI server**
```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

3. **Enable HTTPS/SSL**
   - Use a reverse proxy like Nginx
   - Obtain SSL certificate (Let's Encrypt)

4. **Database backups**
   - Set up automated PostgreSQL backups

5. **Monitoring & Logging**
   - Implement application logging
   - Set up error tracking (Sentry, etc.)
   - Monitor database performance

## Contributing

1. Create a feature branch
2. Make your changes
3. Run tests and linters
4. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues, questions, or suggestions, please open an issue or contact the development team.
