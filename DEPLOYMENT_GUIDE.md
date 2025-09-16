# Render Deployment Guide - Smart Tourist Safety API

## 🚀 Quick Deployment Steps

### 1. **Prepare Your Repository**
Make sure all files are committed to GitHub:
```bash
git add .
git commit -m "Prepare for Render deployment"
git push origin main
```

### 2. **Deploy on Render**

1. **Go to [render.com](https://render.com)**
2. **Sign up/Login** with GitHub
3. **Click "New +"** → **"Web Service"**
4. **Connect your GitHub repository**
5. **Configure the service:**

#### **Basic Settings:**
- **Name**: `smart-tourist-safety-api`
- **Environment**: `Python 3`
- **Region**: `Oregon (US West)` or `Frankfurt (EU)`
- **Branch**: `main`

#### **Build & Deploy:**
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`

#### **Advanced Settings:**
- **Python Version**: `3.11.0`
- **Auto-Deploy**: `Yes` (for automatic deployments)

### 3. **Environment Variables (Optional)**
Add these in Render dashboard under "Environment":
```
DEBUG=false
HOST=0.0.0.0
PYTHON_VERSION=3.11.0
```

### 4. **Deploy!**
Click **"Create Web Service"** and wait for deployment.

## 📋 **Your API Endpoints**

After deployment, your API will be available at:
```
https://your-app-name.onrender.com
```

### **Available Endpoints:**
- **API Documentation**: `https://your-app-name.onrender.com/docs`
- **Safety Scoring**: `https://your-app-name.onrender.com/api/v1/safety-score`
- **Risk Heatmap**: `https://your-app-name.onrender.com/api/v1/risk-heatmap/visualize`
- **FIR Generator**: `https://your-app-name.onrender.com/fir/generate-fir`
- **Health Check**: `https://your-app-name.onrender.com/health`

## 🔧 **For Mobile App Integration**

Update your mobile app's API base URL:
```javascript
// React Native / Expo
const API_BASE_URL = 'https://your-app-name.onrender.com';

// Flutter
const String apiBaseUrl = 'https://your-app-name.onrender.com';

// Ionic / Capacitor
const API_BASE_URL = 'https://your-app-name.onrender.com';
```

## 📱 **Testing Your Deployment**

### **1. Test API Health:**
```bash
curl https://your-app-name.onrender.com/health
```

### **2. Test Safety Scoring:**
```bash
curl -X POST "https://your-app-name.onrender.com/api/v1/safety-score" \
  -H "Content-Type: application/json" \
  -d '{
    "tourist_id": "test123",
    "age": 25,
    "group_size": 2,
    "current_location": [26.144, 91.736],
    "time_of_day": "day",
    "weather": "clear"
  }'
```

### **3. Test Heatmap:**
```bash
curl -X POST "https://your-app-name.onrender.com/api/v1/risk-heatmap/visualize" \
  -H "Content-Type: application/json" \
  -d '{
    "region_bounds": {
      "min_lat": 26.0,
      "max_lat": 26.3,
      "min_lon": 91.6,
      "max_lon": 92.0
    },
    "grid_size_km": 2
  }'
```

## 🚨 **Important Notes**

### **Render Free Tier Limitations:**
- **Sleeps after 15 minutes** of inactivity
- **Cold start** takes 30-60 seconds
- **512MB RAM** limit
- **No persistent storage**

### **For Production:**
- **Upgrade to paid plan** ($7/month) for:
  - No sleep mode
  - Faster cold starts
  - More RAM
  - Better performance

## 🔄 **Automatic Deployments**

Render automatically deploys when you push to GitHub:
```bash
git add .
git commit -m "Update API"
git push origin main
# Render will automatically deploy the changes
```

## 📊 **Monitoring**

- **Logs**: Available in Render dashboard
- **Metrics**: CPU, Memory usage
- **Uptime**: Monitor service availability

## 🆘 **Troubleshooting**

### **Common Issues:**

1. **Build Fails**: Check `requirements.txt` syntax
2. **App Crashes**: Check logs in Render dashboard
3. **Slow Response**: Normal for free tier (cold starts)
4. **CORS Issues**: Update CORS origins in `main.py`

### **Debug Commands:**
```bash
# Check if app is running
curl https://your-app-name.onrender.com/health

# Check API docs
open https://your-app-name.onrender.com/docs
```

## 🎉 **Success!**

Your Smart Tourist Safety API is now live and ready for:
- ✅ Web applications
- ✅ Mobile applications  
- ✅ Third-party integrations
- ✅ Production use

**API Base URL**: `https://your-app-name.onrender.com`
**Documentation**: `https://your-app-name.onrender.com/docs`
