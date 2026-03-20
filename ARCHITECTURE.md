# LMS API Architecture & Design

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Client Applications                      │
│              (Web, Mobile, Desktop, Third-party)            │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Application                       │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              Route Handlers                            │ │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ │ │
│  │  │ Auth     │ │ Learner  │ │ Admin    │ │ Manager  │ │ │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │         Middleware (Security, CORS, etc)              │ │
│  └────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐ │
│  │         Business Logic & Data Access                  │ │
│  │  ┌──────────────────────────────────────────────────┐ │ │
│  │  │    SQLAlchemy ORM (Models)                       │ │ │
│  │  └──────────────────────────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────┘ │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              PostgreSQL Database                            │
│  ┌────────────┐ ┌────────────┐ ┌────────────────────────┐ │
│  │ Users      │ │ Courses    │ │ Analytics & Scores    │ │
│  ├────────────┤ ├────────────┤ ├────────────────────────┤ │
│  │ Roles      │ │ Chapters   │ │ Retention Scores      │ │
│  │ Org        │ │ Topics     │ │ Bloom Config          │ │
│  │ Auth       │ │ Quiz Info  │ │ Business Rules        │ │
│  └────────────┘ └────────────┘ └────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Request Flow

1. **Client sends request** to FastAPI endpoint
2. **Requestvalidation** - Pydantic schemas validate input
3. **Authentication** - JWT token verification
4. **Authorization** - Role-based access control check
5. **Business Logic** - Route handler processes request
6. **Data Access** - SQLAlchemy ORM queries database
7. **Response** - Pydantic schema serializes output
8. **Client receives** JSON response

## Module Responsibilities

### `app/core/`
- **config.py**: Environment configuration management
- **security.py**: JWT authentication, password hashing, role verification

### `app/db/`
- **database.py**: PostgreSQL connection pool and session management
- **base.py**: SQLAlchemy declarative base

### `app/models/`
- **user.py**: User and role definitions
- **course.py**: Course, chapter, topic structures
- **quiz.py**: Questions, options, quiz sessions
- **ai.py**: AI conversations, remedial assignments
- **scores.py**: Analytics, retention scores, configurations

### `app/schemas/`
- Pydantic models for request/response validation
- Input: Request DTO (Data Transfer Object)
- Output: Response DTO
- Handles serialization/deserialization

### `app/routes/`
- **auth.py**: Authentication and authorization endpoints
- **learner.py**: Student-facing endpoints
- **admin.py**: System administration endpoints
- **manager.py**: Team management endpoints
- **internal.py**: Internal service APIs

## Data Model Relationships

```
User (1) ─────────── (N) UserAttempt (N) ─────────── (1) Course
 │
 ├─── (1) ─────────── (N) AIConversation ─── (N) AIMessage
 │
 ├─── (1) ─────────── (N) RetentionScore
 │
 └─── (1) ─────────── (N) RemediationAssignment ─── (1) Topic

Course (1) ─────────── (N) Chapter ─────────── (1) Topic (N) ─────────── (1) QuestionBank
                                                                                    │
                                                                                    └─── (N) QuestionOption

QuizSession (1) ─────────── (N) AttemptDetail ─── (1) QuestionBank
                 (1) ─────────── (N) QuestionBank
```

## Security Architecture

1. **JWT Authentication**
   - Stateless token-based auth
   - Access token + expiration
   - Token signing with SECRET_KEY

2. **Password Security**
   - Bcrypt hashing
   - Automatic verification

3. **Authorization**
   - Role-based access control (RBAC)
   - Role verification on protected routes

4. **Input Validation**
   - Pydantic schema validation
   - Type checking
   - Business logic validation

5. **CORS Configuration**
   - Controlled cross-origin requests
   - Configurable allowed origins

## Database Indexing Strategy

Primary indexes for performance:
- **users**: email (authentication), org_id (team filtering)
- **quiz_sessions**: user_id, course_id (user's quizzes)
- **attempt_details**: quiz_session_id (quiz results)
- **ai_conversations**: user_id (user's chats)
- **retention_scores**: user_id (user analytics)
- **question_bank**: topic_id (course content)

## Caching Opportunities

Potential caching layers:
- Question bank by topic (likely repeated requests)
- Bloom configuration (rarely changes)
- Business rules (rarely changes)
- User course progress (cached until update)

## Scalability Considerations

1. **Database**
   - Connection pooling (pre-ping enabled)
   - Query indexing optimized
   - Consider read replicas for analytics

2. **API Server**
   - Stateless design allows horizontal scaling
   - Use Gunicorn/Uvicorn workers
   - Load balancer for distribution

3. **Caching**
   - Redis for session caching
   - Database query result caching

4. **Async Operations**
   - Use Celery for AI processing
   - Async tasks for score calculations

## Error Handling

- **400 Bad Request**: Invalid input
- **401 Unauthorized**: Missing/invalid token
- **403 Forbidden**: Insufficient permissions
- **404 Not Found**: Resource doesn't exist
- **409 Conflict**: Data conflicts (duplicate emails)
- **500 Internal Server Error**: Unexpected errors

## API Response Format

```json
{
  "status": "success|error",
  "data": {},
  "error": null,
  "timestamp": "2024-03-18T12:00:00Z"
}
```

## Future Enhancements

1. **AI Integration**
   - OpenAI GPT integration for conversations
   - Question generation with AI
   - Automated summarization

2. **Analytics**
   - Real-time dashboard with WebSockets
   - Advanced reporting and exports
   - ML-based prediction models

3. **Features**
   - File uploads (documents, media)
   - Video streaming integration
   - Notifications system
   - Peer collaboration tools

4. **Performance**
   - GraphQL endpoint as alternative to REST
   - WebSocket for real-time updates
   - Streaming responses for large data

5. **Compliance**
   - Audit logging
   - Data retention policies
   - GDPR compliance
   - SOC2 certification
