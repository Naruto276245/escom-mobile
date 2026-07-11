# GitHub Actions APK Build Setup

## Quick Start Guide

### Step 1: Create GitHub Repository
1. Go to https://github.com/new
2. Repository name: `escom-mobile` (or your preferred name)
3. Make it **Public** (free Actions minutes)
4. Click "Create repository"

### Step 2: Push Your Code
Open PowerShell/CMD in your project directory:

```bash
cd "c:\Users\Administrator\Desktop\Manus project"
git init
git add .
git commit -m "Initial commit - ESCOM mobile app"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/escom-mobile.git
git push -u origin main
```

**Replace `YOUR_USERNAME` with your actual GitHub username.**

### Step 3: Trigger Build
- Go to your repository on GitHub
- Click the "Actions" tab
- You'll see the "Build Android APK" workflow running
- Wait for it to complete (10-15 minutes)

### Step 4: Download APK
1. Go to the Actions tab
2. Click on the completed workflow run
3. Scroll down to "Artifacts"
4. Download `escom-mobile-apk`
5. Extract the ZIP file
6. Install the APK on your Android device

## Manual Build Trigger
To build without pushing code:
1. Go to Actions tab
2. Select "Build Android APK"
3. Click "Run workflow"
4. Click "Run workflow" button

## Troubleshooting

**Build fails?**
- Check the Actions tab for error logs
- Make sure `buildozer.spec` is in the `escom_system` directory
- Ensure all mobile files are committed

**No artifact?**
- Wait for the workflow to complete (green checkmark)
- Refresh the page
- Check the "Artifacts" section at the bottom

**Can't install APK?**
- Enable "Install from unknown sources" on your Android device
- Make sure you downloaded the correct APK file

## Workflow Details
- Triggers on push to main/master branch
- Can be triggered manually
- Builds debug APK
- Stores APK for 30 days
- Uses Python 3.10 and Buildozer in Ubuntu environment
