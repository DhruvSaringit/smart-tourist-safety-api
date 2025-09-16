# 🚀 Render Deployment Checklist

## ✅ **Pre-Deployment Checklist**

### **1. Files Ready**
- [ ] `main.py` - Main FastAPI application
- [ ] `requirements.txt` - Python dependencies
- [ ] `api/scoring.py` - Safety scoring endpoint
- [ ] `api/heatmap.py` - Risk heatmap endpoint
- [ ] `api/fir_generator.py` - FIR generation endpoint
- [ ] `api/anomaly.py` - Anomaly detection endpoint
- [ ] `api/train.py` - Model training endpoint
- [ ] `models/` directory with trained models
- [ ] `data/` directory with training data

### **2. Git Repository**
- [ ] Repository initialized: `git init`
- [ ] All files added: `git add .`
- [ ] Initial commit: `git commit -m "Initial commit"`
- [ ] Pushed to GitHub: `git push origin main`

### **3. Dependencies**
- [ ] All dependencies in `requirements.txt`
- [ ] No version conflicts
- [ ] Production-ready versions

## 🎯 **Deployment Steps**

### **Step 1: Go to Render**
1. Visit [render.com](https://render.com)
2. Sign up/Login with GitHub account
3. Authorize Render to access your repositories

### **Step 2: Create Web Service**
1. Click **"New +"** → **"Web Service"**
2. Connect your GitHub repository
3. Select the repository containing your FastAPI app

### **Step 3: Configure Service**

#### **Basic Settings:**
- **Name**: `smart-tourist-safety-api`
- **Environment**: `Python 3`
- **Region**: Choose closest to your users
- **Branch**: `main`

#### **Build & Deploy:**
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`

#### **Advanced Settings:**
- **Python Version**: `3.11.0`
- **Auto-Deploy**: `Yes`

### **Step 4: Environment Variables (Optional)**
Add these in the Environment tab:
```
DEBUG=false
HOST=0.0.0.0
PYTHON_VERSION=3.11.0
```

### **Step 5: Deploy**
1. Click **"Create Web Service"**
2. Wait for build to complete (5-10 minutes)
3. Note your service URL

## 🧪 **Post-Deployment Testing**

### **1. Health Check**
```bash
curl https://your-app-name.onrender.com/health
```
**Expected Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-09-16T..."
}
```

### **2. API Documentation**
Visit: `https://your-app-name.onrender.com/docs`
- Should show FastAPI interactive documentation
- All endpoints should be visible

### **3. Test Safety Scoring**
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

### **4. Test Heatmap**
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

### **5. Test FIR Generation**
```bash
curl -X POST "https://your-app-name.onrender.com/fir/generate-fir" \
  -H "Content-Type: application/json" \
  -d '{
    "police_station": "Test Station",
    "district": "Test District",
    "tourist_name": "John Doe",
    "nationality": "Indian",
    "digital_id": "DID123",
    "incident_type": "Panic Button",
    "last_location": [26.144, 91.736],
    "incident_time": "2025-09-16T10:00:00"
  }'
```

## 📱 **Mobile App Integration**

### **Update API Base URL**
```javascript
// React Native
const API_BASE_URL = 'https://your-app-name.onrender.com';

// Flutter
const String apiBaseUrl = 'https://your-app-name.onrender.com';

// Ionic/Capacitor
const API_BASE_URL = 'https://your-app-name.onrender.com';
```

### **Test CORS**
Make sure your mobile app can make requests to the API.

## 🔧 **Troubleshooting**

### **Common Issues:**

1. **Build Fails**
   - Check `requirements.txt` syntax
   - Ensure all dependencies are listed
   - Check Python version compatibility

2. **App Crashes on Start**
   - Check logs in Render dashboard
   - Verify all imports work
   - Check file paths

3. **Slow Response (Free Tier)**
   - Normal for free tier (cold starts)
   - Consider upgrading to paid plan

4. **CORS Issues**
   - Update CORS origins in `main.py`
   - Add your domain to allowed origins

### **Debug Commands:**
```bash
# Check if service is running
curl https://your-app-name.onrender.com/health

# Check specific endpoint
curl https://your-app-name.onrender.com/api/v1/status

# View logs in Render dashboard
```

## 📊 **Monitoring**

### **Render Dashboard:**
- **Logs**: Real-time application logs
- **Metrics**: CPU, Memory usage
- **Deployments**: Build and deployment history
- **Environment**: Environment variables

### **Key Metrics to Monitor:**
- Response time
- Error rate
- Memory usage
- Uptime

## 🎉 **Success Indicators**

- [ ] Health check returns 200 OK
- [ ] API documentation loads correctly
- [ ] All endpoints respond successfully
- [ ] Mobile app can connect to API
- [ ] No errors in logs
- [ ] Fast response times (after cold start)

## 🚀 **Next Steps After Deployment**

1. **Update your mobile app** with the new API URL
2. **Test all functionality** with real data
3. **Monitor performance** and logs
4. **Set up monitoring** for production use
5. **Consider upgrading** to paid plan for better performance

---

**Your Smart Tourist Safety API is now live! 🎉**
**URL**: `https://your-app-name.onrender.com`
**Docs**: `https://your-app-name.onrender.com/docs`
