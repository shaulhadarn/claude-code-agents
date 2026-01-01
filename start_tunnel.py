#!/usr/bin/env python3
"""
Create a public ngrok tunnel to the Flask app.
"""

from pyngrok import ngrok
import time

# Kill any existing tunnels
ngrok.kill()

# Create tunnel to Flask app on port 5000
print("\n" + "="*60)
print("Creating public tunnel to Agent Orchestration Framework...")
print("="*60 + "\n")

try:
    # Start ngrok tunnel
    http_tunnel = ngrok.connect(5000, bind_tls=True)

    public_url = http_tunnel.public_url

    print("✅ Tunnel created successfully!")
    print("\n" + "="*60)
    print("PUBLIC URL:")
    print(f"  {public_url}")
    print("="*60 + "\n")

    print("📋 Share this URL with anyone to access your app!")
    print("🌐 The app will be accessible until you stop this script\n")
    print("Press Ctrl+C to stop the tunnel...")
    print("="*60 + "\n")

    # Keep the tunnel alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping tunnel...")
        ngrok.kill()
        print("✅ Tunnel stopped\n")

except Exception as e:
    print(f"❌ Error creating tunnel: {e}")
    print("\nMake sure the Flask app is running on port 5000")
    print("Run: python ui/app.py\n")
