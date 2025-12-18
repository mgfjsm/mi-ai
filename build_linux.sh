#!/bin/bash
# Build script for AI Assistant on Linux
# Creates a .deb package for distribution

echo "===== AI Assistant Linux Build Script ====="
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Step 1: Create virtual environment
echo "Step 1: Creating virtual environment..."
if [ ! -d venv ]; then
    python3 -m venv venv
    echo "Virtual environment created."
else
    echo "Virtual environment already exists."
fi

# Step 2: Activate virtual environment
echo
echo "Step 2: Activating virtual environment..."
source venv/bin/activate

# Step 3: Install dependencies
echo
echo "Step 3: Installing dependencies..."
pip install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Error installing dependencies"
    exit 1
fi

# Step 4: Install build tools
echo
echo "Step 4: Installing build tools..."
pip install -q pyinstaller

# Step 5: Initialize database
echo
echo "Step 5: Initializing database..."
python main.py --initialize-db
if [ $? -ne 0 ]; then
    echo "Warning: Database initialization had issues but continuing..."
fi

# Step 6: Build executable
echo
echo "Step 6: Building executable..."
pyinstaller \
    --name "AIAssistant" \
    --windowed \
    --icon=assets/icon.png \
    --add-data "configs:configs" \
    --add-data "src:src" \
    --add-data "ui:ui" \
    --add-data "assets:assets" \
    --hidden-import=sklearn.neighbors._typedefs \
    --hidden-import=sklearn.tree._utils \
    --collect-all vosk \
    --collect-all pyttsx3 \
    --onefile \
    main.py

if [ $? -ne 0 ]; then
    echo "Error building executable"
    exit 1
fi

# Step 7: Create .deb package structure
echo
echo "Step 7: Creating .deb package..."
mkdir -p debian/DEBIAN debian/usr/local/bin debian/usr/share/applications debian/usr/share/pixmaps

# Copy executable
cp dist/AIAssistant debian/usr/local/bin/

# Create control file
cat > debian/DEBIAN/control << EOF
Package: ai-assistant
Version: 1.0.0
Architecture: amd64
Maintainer: AI Assistant Team
Description: Python-based multilingual AI assistant with offline/online support
EOF

# Create desktop entry
cat > debian/usr/share/applications/ai-assistant.desktop << EOF
[Desktop Entry]
Type=Application
Name=AI Assistant
Exec=/usr/local/bin/AIAssistant
Icon=ai-assistant
Categories=Utility;
EOF

# Build .deb package
dpkg-deb --build debian ai-assistant_1.0.0_amd64.deb

echo
echo "Build completed successfully!"
echo "Package location: ai-assistant_1.0.0_amd64.deb"
echo
echo "To install: sudo dpkg -i ai-assistant_1.0.0_amd64.deb"
