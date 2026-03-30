#!/bin/bash
# SmartCampus+ Quick Start Guide

echo "🚀 SmartCampus+ - Starting Backend Server"
echo "=========================================="
echo ""
echo "Prerequisites:"
echo "✓ Python 3.7+"
echo "✓ pip installed"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install flask flask-cors opencv-python numpy Pillow -q

# Start the server
echo ""
echo "✅ Starting Flask server..."
echo "🌐 Server will run at: http://localhost:5000"
echo "🎨 Frontend at: Open index.html in your browser"
echo ""
echo "Login with:"
echo "  Student: student@campus.edu / student123"
echo "  Admin: admin@campus.edu / admin123"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python app.py
