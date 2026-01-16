# 🛡️ Aadhaar Integrity Shield - Deployment Guide

## 🎯 Recommended Deployment Solutions

### 1. **Streamlit Share (Quickest Start)**
```bash
# Navigate to your project directory
cd "d:\My Projects\project 1\streamlit\UIAID"

# Run with share option to get public URL
streamlit run app.py --share
```
- ✅ Instant deployment
- ✅ Free to use
- ✅ No server setup
- ⚠️ Limited to 1GB data

### 2. **Railway.app (Containerized)**
```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Login to Railway
railway login

# 3. Link your project
railway init

# 4. Deploy
railway up
```
- ✅ Auto-deploys from GitHub
- ✅ Free tier available
- ✅ Great scaling options
- ✅ Built-in environment variables

### 3. **Render.com (Server-based)**
- Create a new "Web Service"
- Connect your GitHub repository
- Choose "Docker" as environment
- Use the provided Dockerfile
- Set environment variables as needed

### 4. **Hugging Face Spaces (ML-focused)**
- Fork the repository to your GitHub
- Create a new Space on Hugging Face
- Choose "Docker" or "Streamlit" SDK
- Point to your repository

## 🐳 Docker Deployment (Most Flexible)

### Build and Run Locally:
```bash
# Build the image
docker build -t aadhaar-integrity-shield .

# Run the container
docker run -p 8501:8501 aadhaar-integrity-shield
```

### Deploy to Container Services:
```bash
# Tag for your registry
docker tag aadhaar-integrity-shield username/aadhaar-integrity-shield:latest

# Push to registry
docker push username/aadhaar-integrity-shield:latest
```

## ☁️ Cloud Provider Specific Instructions

### AWS (Elastic Beanstalk)
1. Create a zip of your application
2. Create new EB application
3. Upload zip file
4. Set environment variables

### Google Cloud Run
1. Enable Container Registry API
2. Build and push container
3. Deploy to Cloud Run

### Azure Container Instances
1. Create container registry
2. Push image to registry
3. Deploy container instance

## 📊 Required Environment Variables

```bash
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_HEADLESS=true
STREAMLIT_SERVER_ENABLE_CORS=false
STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=false
STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
PYTHONPATH=/app
```

## 📁 Data Directory Setup

Your Aadhaar biometric data should be placed in:
```
api_data_aadhar_biometric/
├── api_data_aadhar_biometric_0_500000.csv
├── api_data_aadhar_biometric_500000_1000000.csv
├── api_data_aadhar_biometric_1000000_1500000.csv
└── api_data_aadhar_biometric_1500000_1861108.csv
```

## 🚨 Troubleshooting Common Issues

### Port Binding Errors
- Ensure the container exposes port 8501
- Use `--server.address 0.0.0.0` flag

### Memory Issues
- Increase container memory to at least 2GB
- Add swap space if needed

### Dependency Issues
- Ensure all packages in requirements.txt are compatible
- Check Python version compatibility (3.8+ required)

### File Access Issues
- Ensure data files have proper read permissions
- Mount volumes correctly in containerized environments

## 📋 Pre-deployment Checklist

- [ ] Requirements.txt contains all dependencies
- [ ] Dockerfile is properly configured
- [ ] Data files are accessible
- [ ] Environment variables are set
- [ ] Health checks are working
- [ ] CORS settings are configured properly