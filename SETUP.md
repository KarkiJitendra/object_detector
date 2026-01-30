# Quick Setup Guide

## ⚠️ Important: Python Version

**The application works best with Python 3.11 or earlier**

If you're using Python 3.14, you may encounter PyTorch DLL errors on Windows.

### Recommended Solution: Use Python 3.11

1. **Download Python 3.11**: https://www.python.org/downloads/release/python-3119/
2. **Install Python 3.11** (make sure to check "Add to PATH")
3. **Create a virtual environment**:
   ```bash
   cd C:\Radiant\DataScience
   py -3.11 -m venv venv
   venv\Scripts\activate
   ```
4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
5. **Run migrations**:
   ```bash
   python manage.py migrate
   ```
6. **Start the server**:
   ```bash
   python manage.py runserver
   ```

## Alternative: Fix for Python 3.14 (if you prefer to keep it)

### Option 1: Install Visual C++ Redistributable

1. Download: https://aka.ms/vs/17/release/vc_redist.x64.exe
2. Run the installer
3. Restart your computer
4. Try running the server again

### Option 2: Use Different PyTorch Build

```bash
pip uninstall -y torch torchvision
pip install torch==2.2.0 torchvision==0.17.0 --index-url https://download.pytorch.org/whl/cpu
python manage.py migrate
python manage.py runserver
```

## Access the Application

Once the server is running, open your browser to:
**http://localhost:8000**

## First Time Use

- The YOLOv8 model (~6MB) will download automatically on first detection
- Grant camera permission when using Live Camera feature
- Supported formats:
  - Images: JPG, PNG, WEBP
  - Videos: MP4, AVI, MOV

## Troubleshooting

If you still encounter issues:

1. Make sure you're using Python 3.11 (recommended)
2. Ensure Visual C++ Redistributables are installed
3. Try creating a fresh virtual environment
4. Check that all dependencies installed successfully
