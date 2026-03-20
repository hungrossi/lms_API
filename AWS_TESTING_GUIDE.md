# AWS Testing Guide - LMS API

This guide provides step-by-step instructions for testing the LMS API on AWS EC2 with PostgreSQL.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [AWS Setup](#aws-setup)
3. [Database Setup](#database-setup)
4. [Application Deployment](#application-deployment)
5. [Testing the API](#testing-the-api)
6. [Performance Testing](#performance-testing)
7. [Monitoring & Logging](#monitoring--logging)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Local Machine Requirements
- AWS Account with appropriate permissions
- AWS CLI v2 installed and configured
- SSH client (built-in on Linux/Mac, PuTTY on Windows)
- Postman or curl for API testing
- Git for code management

### Required AWS Services
- EC2 (for application hosting)
- RDS PostgreSQL (for database) or self-hosted PostgreSQL
- Security Groups (for network access)
- Elastic IPs (optional, for static IP)
- CloudWatch (for monitoring)

### Code Requirements
- Application code pushed to repository (GitHub, CodeCommit, etc.)
- `requirements.txt` with all dependencies
- `.env.example` file for configuration reference

---

## AWS Setup

### Step 1: Create EC2 Instance for Application

#### Using AWS Console:

1. **Navigate to EC2 Dashboard**
   - Go to AWS Console → EC2 → Instances → Launch Instance

2. **Configure Instance**
   ```
   Name: lms-api-server
   AMI: Ubuntu 22.04 LTS (ami-0c55b159cbfafe1f0)
   Instance Type: t3.medium or t3.large
   ```

3. **Storage Configuration**
   ```
   Volume Size: 25-30 GB
   Volume Type: gp3 (General Purpose SSD)
   Delete on Termination: Enabled
   ```

4. **Network Configuration**
   - VPC: Default or your custom VPC
   - Auto-assign Public IP: Enable
   - Subnet: Any public subnet

5. **Security Group**
   Create new security group named `lms-api-sg`:
   ```
   Inbound Rules:
   - SSH (22): 0.0.0.0/0 or your IP
   - HTTP (80): 0.0.0.0/0
   - HTTPS (443): 0.0.0.0/0
   - Custom TCP (8000): 0.0.0.0/0
   
   Outbound Rules:
   - All traffic allowed by default
   ```

6. **Key Pair**
   - Create new key pair: `lms-api-key`
   - Download `.pem` file (save securely)

7. **Launch Instance**
   - Review and launch
   - Wait for instance to reach "running" state

#### Using AWS CLI:

```bash
# Get latest Ubuntu 22.04 AMI ID
AMI_ID=$(aws ec2 describe-images \
  --owners 099720109477 \
  --filters "Name=name,Values=ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*" \
  --query 'sort_by(Images, &CreationDate)[-1].ImageId' \
  --output text)

# Launch instance
aws ec2 run-instances \
  --image-id $AMI_ID \
  --instance-type t3.medium \
  --key-name lms-api-key \
  --security-groups lms-api-sg \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=lms-api-server}]' \
  --block-device-mappings 'DeviceName=/dev/sda1,Ebs={VolumeSize=25,VolumeType=gp3,DeleteOnTermination=true}'
```

### Step 2: Create PostgreSQL Database

#### Option A: Using AWS RDS (Recommended for Production)

```bash
# Create RDS instance
aws rds create-db-instance \
  --db-instance-identifier lms-database \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 14.10 \
  --master-username postgres \
  --master-user-password YOUR_SECURE_PASSWORD \
  --allocated-storage 20 \
  --storage-type gp2 \
  --publicly-accessible false \
  --no-multi-az \
  --db-security-groups default
```

**Configuration:**
```
Instance: db.t3.micro (for testing) or db.t3.small (production)
Storage: 20-50 GB
Backup: 7-day retention
Multi-AZ: Disabled (testing) / Enabled (production)
Performance Insights: Disabled (testing) / Enabled (production)
```

#### Option B: Self-Hosted PostgreSQL on EC2

Run on the EC2 instance:
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install PostgreSQL
sudo apt install -y postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database and user
sudo -u postgres psql << EOF
CREATE DATABASE lms_db;
CREATE USER lms_user WITH PASSWORD 'your_password_here';
GRANT ALL PRIVILEGES ON DATABASE lms_db TO lms_user;
ALTER DATABASE lms_db OWNER TO lms_user;
\q
EOF
```

---

## Database Setup

### Step 1: Connect to Database

#### For RDS:
```bash
# Get RDS endpoint
RDS_ENDPOINT=$(aws rds describe-db-instances \
  --db-instance-identifier lms-database \
  --query 'DBInstances[0].Endpoint.Address' \
  --output text)

# Connect from EC2 instance
psql -h $RDS_ENDPOINT -U postgres -d lms_db
```

#### For Self-Hosted:
```bash
# SSH into EC2
ssh -i lms-api-key.pem ubuntu@YOUR_EC2_IP

# Connect locally
psql -U lms_user -d lms_db
```

### Step 2: Initialize Database Schema

```bash
# From EC2 instance, download schema
git clone YOUR_REPO_URL /home/ubuntu/lms
cd /home/ubuntu/lms

# Apply schema
psql -U lms_user -d lms_db < schema.sql

# Verify tables
psql -U lms_user -d lms_db -c "\dt"
```

---

## Application Deployment

### Step 1: Connect to EC2 Instance

```bash
# From local machine
ssh -i lms-api-key.pem ubuntu@YOUR_EC2_PUBLIC_IP

# Accept host key when prompted (yes)
```

### Step 2: Install Python and Dependencies

```bash
# Update package manager
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install -y python3.11 python3.11-venv python3.11-dev

# Install system dependencies
sudo apt install -y git curl wget build-essential libpq-dev

# Set Python alias
echo "alias python=python3.11" >> ~/.bashrc
source ~/.bashrc
```

### Step 3: Clone and Setup Application

```bash
# Clone repository
git clone YOUR_REPO_URL /home/ubuntu/lms
cd /home/ubuntu/lms

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

```bash
# Create .env file
cat > .env << 'EOF'
# Database Configuration
DATABASE_URL=postgresql://lms_user:your_password@RDS_ENDPOINT:5432/lms_db

# Security
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS Configuration
ALLOWED_ORIGINS=http://YOUR_EC2_IP:8000,http://localhost:3000,https://yourdomain.com

# Logging
LOG_LEVEL=INFO
LOG_DIR=/home/ubuntu/lms/logs

# API Configuration
API_VERSION=1.0.0
ENVIRONMENT=production
EOF

# Secure the file
chmod 600 .env
```

**For RDS Database URL:**
```
DATABASE_URL=postgresql://lms_user:password@lms-database.xxxxx.us-east-1.rds.amazonaws.com:5432/lms_db
```

### Step 5: Run Application

#### Option A: Direct Execution (Testing Only)

```bash
# Activate virtual environment
source venv/bin/activate

# Run Uvicorn server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Output should show:
# Uvicorn running on http://0.0.0.0:8000
```

#### Option B: Production Setup with Systemd

```bash
# Create systemd service file
sudo tee /etc/systemd/system/lms-api.service > /dev/null << EOF
[Unit]
Description=LMS API Service
After=network.target

[Service]
Type=notify
User=ubuntu
WorkingDirectory=/home/ubuntu/lms
Environment="PATH=/home/ubuntu/lms/venv/bin"
EnvironmentFile=/home/ubuntu/lms/.env
ExecStart=/home/ubuntu/lms/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=on-failure
RestartSec=10s

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable lms-api.service
sudo systemctl start lms-api.service

# Check status
sudo systemctl status lms-api.service
```

#### Option C: Docker Deployment

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Build image
cd /home/ubuntu/lms
docker build -t lms-api:latest .

# Run container
docker run -d \
  --name lms-api \
  -p 8000:8000 \
  --env-file .env \
  lms-api:latest

# Verify container
docker logs lms-api
docker ps
```

### Step 6: Setup Reverse Proxy (Optional but Recommended)

```bash
# Install Nginx
sudo apt install -y nginx

# Create Nginx configuration
sudo tee /etc/nginx/sites-available/lms-api > /dev/null << 'EOF'
upstream lms_api {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name _;
    
    client_max_body_size 10M;
    
    location / {
        proxy_pass http://lms_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 60s;
    }
    
    location /docs {
        proxy_pass http://lms_api/docs;
    }
    
    location /redoc {
        proxy_pass http://lms_api/redoc;
    }
}
EOF

# Enable configuration
sudo ln -s /etc/nginx/sites-available/lms-api /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test and reload Nginx
sudo nginx -t
sudo systemctl restart nginx
```

---

## Testing the API

### Step 1: Health Check

```bash
# Basic health check
curl http://YOUR_EC2_PUBLIC_IP:8000/health

# Expected response:
# {"status":"healthy","message":"LMS API is up and running"}
```

### Step 2: Authentication Testing

#### Get JWT Token

```bash
# Request:
curl -X POST http://YOUR_EC2_PUBLIC_IP:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "password"
  }'

# Expected response:
# {"access_token":"eyJ0eXAiOiJKV1QiLCJhbGc...","token_type":"bearer"}

# Save token
TOKEN="eyJ0eXAiOiJKV1QiLCJhbGc..."
```

#### Using Postman:

1. **Create New Request**
   - Method: POST
   - URL: `http://YOUR_EC2_PUBLIC_IP:8000/api/v1/auth/login`
   - Body (JSON):
   ```json
   {
     "username": "admin",
     "password": "password"
   }
   ```

2. **Save Token**
   - Click "Tests" tab
   - Add:
   ```javascript
   pm.environment.set("auth_token", pm.response.json().access_token);
   ```

3. **Use Token in Future Requests**
   - Headers → Authorization: `Bearer {{auth_token}}`

### Step 3: Test API Endpoints

#### List Courses (Learner)

```bash
curl -X GET http://YOUR_EC2_PUBLIC_IP:8000/api/v1/learner/courses \
  -H "Authorization: Bearer $TOKEN"
```

#### Get Dashboard

```bash
curl -X GET http://YOUR_EC2_PUBLIC_IP:8000/api/v1/learner/dashboard \
  -H "Authorization: Bearer $TOKEN"
```

#### Get Admin Analytics

```bash
curl -X GET http://YOUR_EC2_PUBLIC_IP:8000/api/v1/admin/analytics \
  -H "Authorization: Bearer $TOKEN"
```

### Step 4: Access API Documentation

Open in browser:
```
http://YOUR_EC2_PUBLIC_IP:8000/docs        (Swagger UI)
http://YOUR_EC2_PUBLIC_IP:8000/redoc       (ReDoc)
```

---

## Performance Testing

### Step 1: Load Testing with Apache Bench

```bash
# Install Apache Bench
sudo apt install -y apache2-utils

# Basic load test
ab -n 1000 -c 10 http://YOUR_EC2_PUBLIC_IP:8000/health

# With authentication
ab -n 1000 -c 10 \
  -H "Authorization: Bearer $TOKEN" \
  http://YOUR_EC2_PUBLIC_IP:8000/api/v1/learner/courses
```

### Step 2: Load Testing with GLocust

```bash
# Install Locust (on your local machine)
pip install locust

# Create locustfile.py
cat > locustfile.py << 'EOF'
from locust import HttpUser, task, between

class LMSUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def health_check(self):
        self.client.get("/health")
    
    @task(2)
    def list_courses(self):
        self.client.get("/api/v1/learner/courses")

EOF

# Run load test
locust -f locustfile.py --host=http://YOUR_EC2_PUBLIC_IP:8000 -u 50 -r 5 --run-time 5m
```

### Step 3: Monitor During Load Test

**On EC2 instance:**

```bash
# Monitor CPU and memory
top

# Monitor network
iftop

# Monitor disk I/O
iostat -x 1

# Check database connections
ssh -i lms-api-key.pem ubuntu@YOUR_EC2_IP
psql -d lms_db -c "SELECT count(*) FROM pg_stat_activity;"
```

---

## Monitoring & Logging

### Step 1: Configure Application Logging

```bash
# Create logs directory
mkdir -p /home/ubuntu/lms/logs
chmod 755 /home/ubuntu/lms/logs

# View application logs
tail -f /home/ubuntu/lms/logs/app.log

# Or with journalctl (if using systemd)
journalctl -u lms-api.service -f
```

### Step 2: Monitor with CloudWatch

```bash
# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i amazon-cloudwatch-agent.deb

# Configure and start
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
  -a fetch-config \
  -m ec2 \
  -s
```

### Step 3: Setup Alarms

```bash
# High CPU usage alarm
aws cloudwatch put-metric-alarm \
  --alarm-name lms-api-high-cpu \
  --alarm-description "Alert if CPU exceeds 80%" \
  --metric-name CPUUtilization \
  --namespace AWS/EC2 \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold

# Database connection alarm
aws cloudwatch put-metric-alarm \
  --alarm-name lms-db-high-connections \
  --alarm-description "Alert if DB connections high" \
  --metric-name DatabaseConnections \
  --namespace AWS/RDS \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold
```

---

## Troubleshooting

### Issue: Cannot Connect to EC2

```bash
# Verify security group
aws ec2 describe-security-groups --group-names lms-api-sg

# Check instance is running
aws ec2 describe-instances --instance-ids i-xxxxxxxx

# Test SSH connectivity
ssh -i lms-api-key.pem -v ubuntu@YOUR_EC2_PUBLIC_IP

# Verify SSH key permissions
chmod 400 lms-api-key.pem
```

### Issue: Application Won't Start

```bash
# Check Python path
which python3.11

# Verify virtual environment
source venv/bin/activate
which python

# Check dependencies
pip list | grep fastapi

# Test import
python -c "import app.main"

# Check for syntax errors
python -m py_compile app/main.py
```

### Issue: Database Connection Fails

```bash
# Test PostgreSQL connection
psql postgresql://lms_user:password@localhost/lms_db

# For RDS, from EC2 instance
psql postgresql://lms_user:password@lms-database.xxx.rds.amazonaws.com/lms_db

# Check connection string in .env
cat .env | grep DATABASE_URL

# Verify credentials
aws rds describe-db-instances --db-instance-identifier lms-database
```

### Issue: Port Already in Use

```bash
# Check what's using port 8000
sudo lsof -i :8000

# Kill process
sudo kill -9 PID

# Or use different port
uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### Issue: High Latency or Slow Responses

```bash
# Check database query performance
psql -d lms_db -c "SELECT query, calls, mean_time FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"

# Monitor active queries
psql -d lms_db -c "SELECT pid, usename, application_name, state, query FROM pg_stat_activity;"

# Check network latency
ping YOUR_EC2_PUBLIC_IP
traceroute YOUR_EC2_PUBLIC_IP
```

### Issue: Memory Exhaustion

```bash
# Check memory usage
free -h

# Check process memory
ps aux | grep uvicorn

# Kill and restart with memory limits
sudo systemctl stop lms-api.service

# Update service file to include memory limits
sudo systemctl edit lms-api.service

# Add under [Service]:
# MemoryLimit=1G
# MemoryAccounting=true
```

---

## Cleanup and Cost Optimization

### Stop Instance (Preserve Data)

```bash
aws ec2 stop-instances --instance-ids i-xxxxxxxx
```

### Terminate Instance (Delete Everything)

```bash
aws ec2 terminate-instances --instance-ids i-xxxxxxxx
```

### Delete RDS Database

```bash
aws rds delete-db-instance \
  --db-instance-identifier lms-database \
  --no-skip-final-snapshot \
  --final-db-snapshot-identifier lms-database-final-snapshot
```

### Release Elastic IP

```bash
aws ec2 release-address --allocation-id eipalloc-xxxxxxxx
```

---

## Checklist for Production Testing

- [ ] EC2 instance running and accessible via SSH
- [ ] Security groups properly configured
- [ ] PostgreSQL database created and accessible
- [ ] Schema initialized
- [ ] Application deployed and running
- [ ] Health check endpoint responding
- [ ] Authentication working (JWT tokens)
- [ ] All API endpoints tested
- [ ] Load testing completed
- [ ] Logging configured and verified
- [ ] CloudWatch monitoring setup
- [ ] Backup strategy implemented
- [ ] Documentation updated
- [ ] Cost alerts configured

---

## Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [AWS EC2 User Guide](https://docs.aws.amazon.com/ec2/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [AWS RDS Documentation](https://docs.aws.amazon.com/rds/)

---

## Support & Contact

For issues or questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review logs: `/home/ubuntu/lms/logs/app.log`
3. Check AWS console for resource status
4. Refer to project README.md for general questions

---

**Last Updated**: March 2026  
**Version**: 1.0  
**Status**: Production Ready
