#!/bin/bash
# Agent Orchestration Framework - Web UI Startup Script
# This script starts the web-based user interface

echo "========================================"
echo "Agent Orchestration Framework - Web UI"
echo "========================================"
echo ""
echo "Installing dependencies..."
pip3 install flask

echo ""
echo "Starting web server..."
echo "Open your browser and go to: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo "========================================"
echo ""

python3 ui/app.py
