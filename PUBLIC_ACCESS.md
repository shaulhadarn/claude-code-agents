# Public Access Guide for Agent Orchestration Framework

## Current Status

✅ **The Flask web server is RUNNING!**

## Access URLs

### Local Access (Same Machine)
```
http://localhost:5000
http://127.0.0.1:5000
```

### Network Access (Same Local Network)
```
http://21.0.0.2:5000
```
Access this URL from any device on the same local network.

## Creating a Public URL

Due to network restrictions in the current environment, external tunneling services cannot be automatically configured. Here are manual options you can use on your local machine:

### Option 1: ngrok (Recommended - Easiest)

1. Download ngrok: https://ngrok.com/download
2. Run these commands:
   ```bash
   # Extract and install ngrok
   unzip ngrok-*.zip

   # Create tunnel
   ./ngrok http 5000
   ```
3. You'll get a public URL like: `https://xxxx-xx-xx-xx.ngrok-free.app`

### Option 2: Cloudflare Tunnel (Free, No Account Needed)

1. Download cloudflared: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/
2. Run:
   ```bash
   cloudflared tunnel --url http://localhost:5000
   ```
3. You'll get a public URL like: `https://xxxx.trycloudflare.com`

### Option 3: localhost.run (SSH-based, No Installation)

```bash
ssh -R 80:localhost:5000 nokey@localhost.run
```
You'll get a public URL in the terminal output.

### Option 4: localtunnel (npm/Node.js required)

```bash
# Install
npm install -g localtunnel

# Run
lt --port 5000
```
You'll get a public URL like: `https://xxxx.loca.lt`

### Option 5: serveo (SSH-based)

```bash
ssh -R 80:localhost:5000 serveo.net
```

### Option 6: Deploy to Cloud Platform

For permanent hosting:

**Render** (Free tier):
1. Sign up at https://render.com
2. Connect your GitHub repo
3. Deploy as a Web Service

**Railway** (Free tier):
1. Sign up at https://railway.app
2. Connect your repo
3. Deploy

**PythonAnywhere** (Free tier):
1. Sign up at https://www.pythonanywhere.com
2. Upload your code
3. Configure web app

**Google Cloud Run** (Pay-as-you-go):
```bash
# Build and deploy
gcloud run deploy agent-orchestrator --source .
```

## Current Server Info

- **Status**: Running in background
- **Port**: 5000
- **Host**: 0.0.0.0 (accessible on all network interfaces)
- **Debug Mode**: Enabled
- **Framework**: Flask 3.1.2

## How to Stop the Server

To stop the Flask server:
```bash
# Find the process
ps aux | grep "python.*app.py"

# Kill it (replace PID with actual process ID)
kill <PID>
```

Or simply restart your terminal session.

## Features Available in the Web UI

Once you access the app, you can:

- **Create Worker Agents** with 5 different specializations
- **Build Orchestrators** by selecting worker combinations
- **Assign Tasks** and monitor execution in real-time
- **View Results** with detailed output
- **Reset System** to start fresh

## Security Note

⚠️ **Important**: When exposing your local server publicly:
- Don't share sensitive data
- Be aware that anyone with the URL can access your app
- The current setup has minimal security (no authentication)
- Consider adding authentication for production use
- Free tunneling services may have bandwidth/connection limits

## Need Help?

If you have issues accessing the app:
1. Check that the Flask server is still running
2. Verify firewall settings allow port 5000
3. Try accessing from the same machine first (localhost:5000)
4. Check your network configuration for local network access

Enjoy using the Agent Orchestration Framework! 🚀
