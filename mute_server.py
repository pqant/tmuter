# mute_server.py
import argparse
import os
import time
import re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pynput.keyboard import Key, Controller
import uvicorn
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Windows window management
try:
    import pygetwindow as gw
    WINDOW_CONTROL_AVAILABLE = True
    logger.info(">> pygetwindow loaded - Teams auto-focus enabled")
except ImportError:
    WINDOW_CONTROL_AVAILABLE = False
    logger.warning(">> pygetwindow not installed - Teams auto-focus disabled")

app = FastAPI()
keyboard = Controller()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def find_teams_window():
    """
    Find Teams window using partial match (more reliable)
    Returns: window object or None
    """
    if not WINDOW_CONTROL_AVAILABLE:
        return None
    
    try:
        # Get all windows
        all_windows = gw.getAllWindows()
        
        # Search patterns (case-insensitive, partial match)
        patterns = [
            r'microsoft teams',
            r'^teams\s',  # "Teams " at start
            r'teams.*meeting',
            r'teams.*call',
        ]
        
        for window in all_windows:
            if not window.title:
                continue
            
            title_lower = window.title.lower()
            
            # Check each pattern
            for pattern in patterns:
                if re.search(pattern, title_lower):
                    logger.info(f">> Found Teams: {window.title}")
                    return window
        
        logger.warning(">> Teams window not found")
        return None
        
    except Exception as e:
        logger.error(f">> Error finding Teams: {e}")
        return None

def focus_teams(max_retries=2):
    """
    Find and focus Teams window with retry logic
    """
    if not WINDOW_CONTROL_AVAILABLE:
        logger.warning(">> Window control not available")
        return False
    
    for attempt in range(max_retries):
        try:
            window = find_teams_window()
            
            if window:
                # Restore if minimized
                if window.isMinimized:
                    window.restore()
                    time.sleep(0.1)
                
                # Activate (bring to front)
                window.activate()
                time.sleep(0.2)
                
                logger.info(f">> Teams focused (attempt {attempt + 1})")
                return True
            
            if attempt < max_retries - 1:
                logger.info(f">> Retry {attempt + 2}/{max_retries}...")
                time.sleep(0.3)
        
        except Exception as e:
            logger.error(f">> Focus error (attempt {attempt + 1}): {e}")
            if attempt < max_retries - 1:
                time.sleep(0.3)
    
    return False

def send_keyboard_shortcut(ctrl=True, shift=True, key='m', retry_on_fail=True):
    """
    Send keyboard shortcut with error handling
    """
    try:
        logger.info(f">> Sending: Ctrl={ctrl}, Shift={shift}, Key={key}")
        
        keys_to_press = []
        if ctrl:
            keys_to_press.append(Key.ctrl)
        if shift:
            keys_to_press.append(Key.shift)
        
        # Press modifier keys
        for k in keys_to_press:
            keyboard.press(k)
            time.sleep(0.01)
        
        # Press main key
        keyboard.press(key)
        time.sleep(0.05)
        keyboard.release(key)
        
        # Release modifiers
        for k in reversed(keys_to_press):
            keyboard.release(k)
        
        logger.info(">> Keyboard shortcut sent")
        return True
        
    except Exception as e:
        logger.error(f">> Keyboard error: {e}")
        
        # Retry once with alternative method
        if retry_on_fail:
            try:
                logger.info(">> Retrying with alternative method...")
                with keyboard.pressed(*([Key.ctrl] if ctrl else []), *([Key.shift] if shift else [])):
                    keyboard.press(key)
                    keyboard.release(key)
                return True
            except Exception as e2:
                logger.error(f">> Retry failed: {e2}")
        
        return False

@app.post("/mute")
@app.get("/mute")
def mute_toggle(apikey: str = ""):
    if apikey != "bobi":
        logger.warning(">> Unauthorized request")
        return {"error": "Unauthorized"}, 401
    
    logger.info("<< Mute request received")
    
    # Try to focus Teams (best effort)
    focused = focus_teams() if WINDOW_CONTROL_AVAILABLE else False
    
    if not focused:
        logger.warning(">> Could not focus Teams, sending shortcut anyway...")
    
    # Send Ctrl+Shift+M regardless of focus success
    success = send_keyboard_shortcut(ctrl=True, shift=True, key='m')
    
    return {
        "status": "success" if success else "partial",
        "message": "Mute toggled" if success else "Shortcut sent but may have failed",
        "teams_focused": focused
    }

@app.get("/focus")
def test_focus(apikey: str = ""):
    """Test endpoint to focus Teams"""
    if apikey != "bobi":
        return {"error": "Unauthorized"}, 401
    
    success = focus_teams() if WINDOW_CONTROL_AVAILABLE else False
    
    return {
        "status": "success" if success else "failed",
        "message": "Teams focused" if success else "Could not find Teams"
    }

@app.get("/debug")
def debug_windows(apikey: str = ""):
    """Debug endpoint - list all windows containing 'teams'"""
    if apikey != "bobi":
        return {"error": "Unauthorized"}, 401
    
    if not WINDOW_CONTROL_AVAILABLE:
        return {"error": "pygetwindow not available"}
    
    try:
        all_windows = gw.getAllWindows()
        teams_windows = [
            {"title": w.title, "visible": w.visible, "minimized": w.isMinimized}
            for w in all_windows
            if w.title and 'teams' in w.title.lower()
        ]
        
        return {
            "teams_windows": teams_windows,
            "total_windows": len(all_windows)
        }
    except Exception as e:
        return {"error": str(e)}

@app.get("/")
def health():
    return {
        "status": "running",
        "message": "Mute server is active",
        "window_control": WINDOW_CONTROL_AVAILABLE,
        "version": "2.0"
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Teams/Zoom Mute Server')
    parser.add_argument(
        '--port', 
        type=int, 
        default=int(os.getenv('MUTE_SERVER_PORT', 8080)),
        help='Port number (default: 8080)'
    )
    parser.add_argument(
        '--host',
        type=str,
        default=os.getenv('MUTE_SERVER_HOST', '0.0.0.0'),
        help='Host address (default: 0.0.0.0)'
    )    
    args = parser.parse_args()
    
    logger.info(f">> Starting Mute Server on {args.host}:{args.port}")
    logger.info(f">> iOS Shortcut URL: http://<YOUR_PC_IP>:{args.port}/mute?apikey=bobi")
    logger.info(f">> Focus Test: http://<YOUR_PC_IP>:{args.port}/focus?apikey=bobi")
    logger.info(f">> Debug: http://<YOUR_PC_IP>:{args.port}/debug?apikey=bobi")
    
    if not WINDOW_CONTROL_AVAILABLE:
        logger.warning(">> Install pygetwindow for Teams auto-focus: pip install pygetwindow")
    
    uvicorn.run(app, host=args.host, port=args.port)