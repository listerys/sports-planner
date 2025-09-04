# 🚀 Free Hosting Guide for Green Sports Planner

## 📋 **Quick Start Options**

### **Option 1: Railway (Recommended)**
1. **Push to GitHub**: Upload your code to a GitHub repository
2. **Connect Railway**: Go to [railway.app](https://railway.app) and connect your GitHub
3. **Deploy**: Railway will automatically detect your Django app and deploy it
4. **Add Database**: In Railway dashboard, add a PostgreSQL database
5. **Set Environment Variables**:
   ```
   SECRET_KEY=your-secret-key
   DEBUG=0
   ALLOWED_HOSTS=your-app.railway.app
   DATABASE_URL=postgresql://user:pass@host:port/db
   ```

### **Option 2: Render**
1. **Push to GitHub**: Upload your code to a GitHub repository
2. **Create Blueprint**: Go to [render.com](https://render.com) and create a new Blueprint
3. **Connect Repository**: Link your GitHub repository
4. **Deploy**: Render will automatically use the `render.yaml` file for configuration
5. **Services Created**:
   - Django Web Service (green-sports-planner)
   - FastAPI Web Service (green-sports-api)
   - PostgreSQL Database (green-sports-db)

### **Option 3: Fly.io**
1. **Install Fly CLI**: `curl -L https://fly.io/install.sh | sh`
2. **Login**: `fly auth login`
3. **Deploy**: `fly deploy`

## 🔧 **Required Environment Variables**

```bash
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=0
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

# Database
DATABASE_URL=postgresql://user:password@host:port/database

# FastAPI
FASTAPI_BASE_URL=https://your-api-domain.com

# Optional APIs
FOURSQUARE_API_KEY=your-key
GOOGLE_MAPS_API_KEY=your-key
ORS_API_KEY=your-key
```

## 📊 **External API Dependencies**

Your app uses these **FREE** APIs:
- ✅ **Open-Meteo** (Weather) - No API key needed
- ✅ **OpenStreetMap Overpass** (Venues) - No API key needed
- ⚠️ **OpenRouteService** (Routing) - Optional, has free tier
- ⚠️ **Foursquare** (Venues) - Optional, has free tier
- ⚠️ **Google Maps** (Maps) - Optional, has free tier

## 🗄️ **Database Migration**

After deployment, run these commands:
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py populate_sports
python manage.py populate_transport_modes
python manage.py populate_achievements
```

## 📁 **Static Files**

The app is configured with WhiteNoise for static file serving. No additional setup needed.

## 🔒 **Security Notes**

- ✅ CSRF protection enabled
- ✅ CORS properly configured
- ✅ Database constraints for data integrity
- ✅ Environment variables for secrets
- ✅ DEBUG=False in production

## 💰 **Cost Breakdown**

| Service | Free Tier | Limits |
|---------|-----------|---------|
| **Railway** | $0/month | 500 hours, 1GB RAM |
| **Render** | $0/month | 750 hours, 512MB RAM |
| **Fly.io** | $0/month | 3 VMs, 256MB RAM each |
| **PostgreSQL** | $0/month | 1GB storage (Railway/Render) |

## 🚀 **Deployment Checklist**

- [ ] Code pushed to GitHub
- [ ] Environment variables set
- [ ] Database created and connected
- [ ] Migrations run
- [ ] Static files collected
- [ ] Superuser created
- [ ] Initial data populated
- [ ] Domain configured (if using custom domain)

## 🆘 **Troubleshooting**

### Common Issues:
1. **Static files not loading**: Check WhiteNoise configuration
2. **Database connection failed**: Verify DATABASE_URL format
3. **CORS errors**: Update ALLOWED_ORIGINS in FastAPI
4. **Migration errors**: Run `python manage.py migrate` manually

### Support:
- Railway: [docs.railway.app](https://docs.railway.app)
- Render: [render.com/docs](https://render.com/docs)
- Fly.io: [fly.io/docs](https://fly.io/docs)
