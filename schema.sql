-- This is the PostgreSQL schema for the LMS database
-- Note: SQLAlchemy will create tables automatically from models,
-- but this provides documentation of the schema structure

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    username VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    full_name VARCHAR,
    role VARCHAR DEFAULT 'learner',
    org_id INTEGER,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Courses table
CREATE TABLE IF NOT EXISTS courses (
    id SERIAL PRIMARY KEY,
    title VARCHAR NOT NULL,
    description TEXT,
    created_by INTEGER REFERENCES users(id),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Chapters table
CREATE TABLE IF NOT EXISTS chapters (
    id SERIAL PRIMARY KEY,
    course_id INTEGER REFERENCES courses(id),
    title VARCHAR NOT NULL,
    description TEXT,
    "order" INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Topics table
CREATE TABLE IF NOT EXISTS topics (
    id SERIAL PRIMARY KEY,
    chapter_id INTEGER REFERENCES chapters(id),
    title VARCHAR NOT NULL,
    description TEXT,
    content TEXT,
    "order" INTEGER,
    difficulty_level VARCHAR,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Question bank table
CREATE TABLE IF NOT EXISTS question_bank (
    id SERIAL PRIMARY KEY,
    topic_id INTEGER REFERENCES topics(id),
    text TEXT NOT NULL,
    question_type VARCHAR,
    bloom_level VARCHAR,
    difficulty VARCHAR,
    is_approved BOOLEAN DEFAULT FALSE,
    created_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Question options table
CREATE TABLE IF NOT EXISTS question_options (
    id SERIAL PRIMARY KEY,
    question_id INTEGER REFERENCES question_bank(id),
    text TEXT,
    is_correct BOOLEAN DEFAULT FALSE,
    "order" INTEGER
);

-- Quiz sessions table
CREATE TABLE IF NOT EXISTS quiz_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    course_id INTEGER REFERENCES courses(id),
    topic_id INTEGER REFERENCES topics(id),
    status VARCHAR,
    score FLOAT,
    total_questions INTEGER,
    correct_answers INTEGER DEFAULT 0,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    submitted_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Attempt details table
CREATE TABLE IF NOT EXISTS attempt_details (
    id SERIAL PRIMARY KEY,
    quiz_session_id INTEGER REFERENCES quiz_sessions(id),
    question_id INTEGER REFERENCES question_bank(id),
    user_answer TEXT,
    is_correct BOOLEAN DEFAULT FALSE,
    time_spent_seconds INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- User attempts table
CREATE TABLE IF NOT EXISTS user_attempts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    course_id INTEGER REFERENCES courses(id),
    status VARCHAR,
    score FLOAT,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- AI conversations table
CREATE TABLE IF NOT EXISTS ai_conversations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    course_id INTEGER REFERENCES courses(id),
    title VARCHAR,
    status VARCHAR DEFAULT 'active',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- AI messages table
CREATE TABLE IF NOT EXISTS ai_messages (
    id SERIAL PRIMARY KEY,
    conversation_id INTEGER REFERENCES ai_conversations(id),
    sender VARCHAR,
    message TEXT,
    tokens_used INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Remedial assignments table
CREATE TABLE IF NOT EXISTS remedial_assignments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    topic_id INTEGER REFERENCES topics(id),
    reason VARCHAR,
    status VARCHAR DEFAULT 'active',
    assigned_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_date TIMESTAMP WITH TIME ZONE
);

-- Retention scores table
CREATE TABLE IF NOT EXISTS retention_scores (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    topic_id INTEGER REFERENCES topics(id),
    week_number INTEGER,
    retention_percentage FLOAT,
    risk_level VARCHAR,
    computed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Bloom config table
CREATE TABLE IF NOT EXISTS bloom_config (
    id SERIAL PRIMARY KEY,
    level VARCHAR UNIQUE,
    pass_threshold FLOAT,
    weight FLOAT,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Business rules table
CREATE TABLE IF NOT EXISTS business_rules (
    id SERIAL PRIMARY KEY,
    rule_name VARCHAR UNIQUE,
    rule_logic VARCHAR,
    is_enabled INTEGER DEFAULT 1,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Sync registry table
CREATE TABLE IF NOT EXISTS sync_registry (
    id SERIAL PRIMARY KEY,
    source VARCHAR,
    entity_type VARCHAR,
    last_sync_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR DEFAULT 'pending',
    error_message VARCHAR,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Documents metadata table
CREATE TABLE IF NOT EXISTS documents_metadata (
    id SERIAL PRIMARY KEY,
    course_id INTEGER REFERENCES courses(id),
    filename VARCHAR,
    file_type VARCHAR,
    sync_status VARCHAR,
    indexed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Course prerequisites table
CREATE TABLE IF NOT EXISTS course_prerequisites (
    id SERIAL PRIMARY KEY,
    course_id INTEGER REFERENCES courses(id),
    prerequisite_course_id INTEGER REFERENCES courses(id)
);

-- Indexes for better query performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_org_id ON users(org_id);
CREATE INDEX idx_courses_created_by ON courses(created_by);
CREATE INDEX idx_chapters_course_id ON chapters(course_id);
CREATE INDEX idx_topics_chapter_id ON topics(chapter_id);
CREATE INDEX idx_question_bank_topic_id ON question_bank(topic_id);
CREATE INDEX idx_question_options_question_id ON question_options(question_id);
CREATE INDEX idx_quiz_sessions_user_id ON quiz_sessions(user_id);
CREATE INDEX idx_quiz_sessions_course_id ON quiz_sessions(course_id);
CREATE INDEX idx_attempt_details_quiz_session_id ON attempt_details(quiz_session_id);
CREATE INDEX idx_user_attempts_user_id ON user_attempts(user_id);
CREATE INDEX idx_user_attempts_course_id ON user_attempts(course_id);
CREATE INDEX idx_ai_conversations_user_id ON ai_conversations(user_id);
CREATE INDEX idx_ai_messages_conversation_id ON ai_messages(conversation_id);
CREATE INDEX idx_remedial_assignments_user_id ON remedial_assignments(user_id);
CREATE INDEX idx_retention_scores_user_id ON retention_scores(user_id);
CREATE INDEX idx_documents_metadata_course_id ON documents_metadata(course_id);
