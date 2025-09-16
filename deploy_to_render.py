#!/usr/bin/env python3
"""
Deployment script for Render.com
This script helps prepare your FastAPI app for Render deployment
"""

import os
import subprocess
import sys

def check_requirements():
    """Check if all required files exist"""
    required_files = [
        'main.py',
        'requirements.txt',
        'api/scoring.py',
        'api/heatmap.py',
        'api/fir_generator.py',
        'api/anomaly.py',
        'api/train.py'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    print("✅ All required files present")
    return True

def check_git_status():
    """Check git status and commit if needed"""
    try:
        # Check if we're in a git repository
        subprocess.run(['git', 'status'], check=True, capture_output=True)
        
        # Check if there are uncommitted changes
        result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        if result.stdout.strip():
            print("📝 Uncommitted changes detected:")
            print(result.stdout)
            
            response = input("Do you want to commit these changes? (y/n): ")
            if response.lower() == 'y':
                subprocess.run(['git', 'add', '.'])
                subprocess.run(['git', 'commit', '-m', 'Deploy to Render'])
                print("✅ Changes committed")
            else:
                print("⚠️  Please commit changes before deploying")
                return False
        else:
            print("✅ No uncommitted changes")
        
        return True
    except subprocess.CalledProcessError:
        print("❌ Not in a git repository. Please initialize git first:")
        print("   git init")
        print("   git add .")
        print("   git commit -m 'Initial commit'")
        return False

def create_render_config():
    """Create render.yaml configuration"""
    render_config = """services:
  - type: web
    name: smart-tourist-safety-api
    env: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.0
      - key: DEBUG
        value: false
      - key: HOST
        value: 0.0.0.0"""
    
    with open('render.yaml', 'w') as f:
        f.write(render_config)
    print("✅ Created render.yaml")

def main():
    """Main deployment preparation"""
    print("🚀 Preparing Smart Tourist Safety API for Render deployment...")
    print("=" * 60)
    
    # Check requirements
    if not check_requirements():
        print("❌ Deployment preparation failed")
        sys.exit(1)
    
    # Check git status
    if not check_git_status():
        print("❌ Git issues detected")
        sys.exit(1)
    
    # Create render config
    create_render_config()
    
    print("\n" + "=" * 60)
    print("🎉 Ready for Render deployment!")
    print("\n📋 Next steps:")
    print("1. Go to https://render.com")
    print("2. Sign up/Login with GitHub")
    print("3. Click 'New +' → 'Web Service'")
    print("4. Connect your GitHub repository")
    print("5. Configure:")
    print("   - Build Command: pip install -r requirements.txt")
    print("   - Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT")
    print("6. Click 'Create Web Service'")
    print("\n🔗 Your API will be available at: https://your-app-name.onrender.com")
    print("📚 API Documentation: https://your-app-name.onrender.com/docs")

if __name__ == "__main__":
    main()
