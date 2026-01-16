# Deployment Configuration for Aadhaar Integrity Shield

## Vercel Deployment Instructions

This Streamlit application cannot be deployed directly to Vercel as it uses a serverless architecture and Streamlit requires a persistent server process. Here are the recommended deployment options:

### Option 1: Docker Container (Recommended)
Create a Dockerfile for containerized deployment:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

CMD ["streamlit", "run", "app.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
```

Deploy to platforms supporting Docker containers:
- AWS ECS
- Google Cloud Run
- Azure Container Instances
- DigitalOcean App Platform

### Option 2: Virtual Machine
Deploy to VM hosting services:
- AWS EC2
- Google Compute Engine
- Azure Virtual Machines
- DigitalOcean Droplets

Run with: `streamlit run app.py --server.port 8501 --server.address 0.0.0.0`

### Option 3: Streamlit Community Cloud (Share)
For sharing with team members: `streamlit run app.py --share`

## Server Requirements

- Python 3.8+
- Minimum 2GB RAM (for processing large datasets)
- Minimum 1GB free disk space

## Environment Variables

If deploying to cloud platforms, set these environment variables:

```bash
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ENABLE_CORS=false
STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=false
STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
```

## Dataset Configuration

Place your Aadhaar biometric data in the `api_data_aadhar_biometric/` directory before deployment.

## Scaling Recommendations

- For up to 10 concurrent users: 2 vCPUs, 4GB RAM
- For up to 50 concurrent users: 4 vCPUs, 8GB RAM
- For up to 100+ concurrent users: 8+ vCPUs, 16GB+ RAM

## Security Considerations

- Use SSL/TLS for production deployments
- Implement authentication before the Streamlit app
- Regular security scanning of dependencies
- Restrict access to sensitive data