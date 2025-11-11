# TMuter - Teams Mute Server

A lightweight HTTP server that allows you to mute/unmute Microsoft Teams from any device on your local network. Perfect for controlling Teams during treadmill workouts :D or when you need hands-free muting.

## Features

- **Remote mute/unmute** - Control Teams from your phone, smartwatch, or any device
- **Auto-focus** - Automatically brings Teams to foreground before sending shortcuts
- **API key authentication** - Simple security with configurable API key
- **iOS Shortcuts compatible** - One-tap mute from your iPhone
- **Lightweight** - Minimal resource usage, runs in background
- **Configurable** - Custom port, work hours, and host settings

## Requirements

- Python 3.7+
- Windows 10/11 (for Teams window management)
- Microsoft Teams (Desktop or Classic)

## Installation

### 1. Clone or Download
```bash
git clone https://github.com/pqant/tmuter.git
cd tmuter
```

### 2. Install Dependencies
```bash
pip install fastapi uvicorn pynput pygetwindow
```

Or using the batch file (recommended):
```bash
start_mute_server.bat
```

The batch file will automatically install missing packages.

## Usage

### Basic Usage
```bash
python mute_server.py --port 5003
```

### With Environment Variables
```bash
set MUTE_SERVER_PORT=5003
python mute_server.py
```

### Command Line Options
```
--port      Port number (default: 8080)
--host      Host address (default: 0.0.0.0)
```

## Configuration

### API Key

Default API key is `bobi`. To change it, edit `mute_server.py`:
```python
if apikey != "your_custom_key":
```

### Auto-Start on Windows

1. Press `Win+R`, type `shell:startup`, press Enter
2. Copy the shortcut of `start_hidden.vbs` into the startup folder
3. Server will start automatically when Windows boots

## API Endpoints

### Mute/Unmute Teams
```
GET/POST http://localhost:5003/mute?apikey=bobi
```

**Response:**
```json
{
  "status": "success",
  "message": "Mute toggled",
  "teams_focused": true
}
```

### Focus Teams Window
```
GET http://localhost:5003/focus?apikey=bobi
```

### Health Check
```
GET http://localhost:5003/
```

**Response:**
```json
{
  "status": "running",
  "message": "Mute server is active",
  "window_control": true
}
```

### Debug Windows
```
GET http://localhost:5003/debug?apikey=bobi
```

Lists all Teams windows found on the system.

## iOS Shortcuts Setup

### 1. Open Shortcuts App

iOS has a built-in Shortcuts app.

### 2. Create New Shortcut

1. Tap **+** (New Shortcut)
2. Add Action > Search: **"Get Contents of URL"**
3. URL: `http://YOUR_PC_IP:5003/mute?apikey=bobi`
4. Method: **GET**
5. Name it: **"Teams Mute"**

### 3. Add to Home Screen

1. Tap the shortcut settings (...)
2. **Add to Home Screen**
3. Choose an icon (🔇)
4. Tap **Add**

### 4. Find Your PC IP Address

On Windows:
```bash
ipconfig
```

Look for `IPv4 Address` (e.g., `192.168.0.109`)

## File Structure
```
tmuter/
├── mute_server.py              # Main server script
├── start_mute_server.bat       # Windows startup script
├── start_hidden.vbs            # Hidden startup launcher
└── README.md                   # This file
```

## Troubleshooting

### Teams Not Focusing

**Problem:** Mute command doesn't work when Teams is minimized.

**Solution:** Install `pygetwindow`:
```bash
pip install pygetwindow
```

### Port Already in Use

**Problem:** `Address already in use` error.

**Solution:** Kill the process using the port:
```bash
netstat -ano | findstr :5003
taskkill /F /PID <PID>
```

Or restart the VBS launcher (it automatically kills old processes).

### Command Not Working

**Problem:** Keyboard shortcut not triggering mute.

**Solutions:**
- Ensure Teams is running
- Check if `Ctrl+Shift+M` is the correct Teams shortcut
  - Open Teams > Settings > Keyboard shortcuts
- Try running the batch file as Administrator

### Cannot Connect from iPhone

**Problem:** iOS Shortcuts shows connection error.

**Solutions:**
- PC and iPhone must be on the same WiFi network
- Check Windows Firewall settings
- Verify server is running: `http://localhost:5003/` in browser

## Security Notes

- Server binds to `0.0.0.0` (all interfaces) for network access
- Use API key authentication for basic security
- Only run on trusted networks (home/office WiFi)
- Change default API key in production

## Advanced Configuration

### Custom Work Hours

Edit `mute_server.py` to add scheduling:
```python
from datetime import datetime

current_hour = datetime.now().hour
if not (9 <= current_hour < 18):
    return {"error": "Outside work hours"}
```

### Multiple Shortcuts

Assign different keys for different actions:
```python
@app.get("/camera")
def toggle_camera(apikey: str = ""):
    # Ctrl+Shift+O for camera
    with keyboard.pressed(Key.ctrl, Key.shift):
        keyboard.press('o')
        keyboard.release('o')
```

## License

MIT License - Feel free to use and modify.

## Contributing

Pull requests welcome! Please ensure:
- Code follows PEP 8 style guide
- Add tests for new features
- Update documentation

## Author

Created for hands-free Teams control during treadmill workouts.

## Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [pynput](https://github.com/moses-palmer/pynput) - Keyboard control
- [pygetwindow](https://github.com/asweigart/PyGetWindow) - Window management