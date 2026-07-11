#!/usr/bin/env python3
"""
Launcher script for the mobile version of ESCOM system
Run this to test the mobile app on desktop
"""
import sys
import os

# Add the mobile directory to the path
mobile_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mobile')
sys.path.insert(0, mobile_dir)

# Change to mobile directory
os.chdir(mobile_dir)

# Run the mobile app
from main import ESCOMMobileApp

if __name__ == "__main__":
    ESCOMMobileApp().run()
