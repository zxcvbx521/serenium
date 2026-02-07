# Serenium Website

Website for Serenium client with user registration and authentication.

## Deployment Instructions

### Deploy to Render.com (Free)

1. Create a GitHub account if you don't have one: https://github.com/signup

2. Create a new repository:
   - Go to https://github.com/new
   - Name: serenium-website
   - Make it Public
   - Don't initialize with README (we already have files)
   - Click "Create repository"

3. Push your code to GitHub:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/serenium-website.git
   git push -u origin main
   ```
   (Replace YOUR_USERNAME with your GitHub username)

4. Deploy on Render.com:
   - Go to https://render.com and sign up (use GitHub to sign in)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Render will auto-detect the render.yaml configuration
   - Click "Create Web Service"
   - Wait 2-3 minutes for deployment

5. Your website will be live at: https://serenium-website.onrender.com

## Local Development

Run locally:
```bash
python backend_server.py
```

Visit: http://localhost:8080

## Features

- User registration and login
- Session management
- Profile page
- Products page
- Clean URLs (no .html extension needed)
