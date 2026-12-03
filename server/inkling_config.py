"""inkling-server settings, all from the environment (see the README's settings table)."""
import os
from pathlib import Path
from urllib.request import ProxyHandler, build_opener

HOME = Path(os.environ.get("INKLING_HOME", Path.home() / ".local/share/inkling"))
SPLASH = Path(os.environ.get("INKLING_SPLASH", HOME / "splash/splash"))
MODEL = Path(os.environ.get("INKLING_MODEL", HOME / "models/Inkling-2-Mini-AD-Q4_K.gguf"))
DRAFT = Path(os.environ.get("INKLING_DRAFT", HOME / "models/Inkling-2-Mini-DFlash2"))
PORT = int(os.environ.get("INKLING_PORT", "8093"))
CONTEXT = os.environ.get("INKLING_CONTEXT", "128K")
SLOTS = int(os.environ.get("INKLING_SLOTS", "5"))
AGENT_MAX = int(os.environ.get("INKLING_AGENT_MAX", "2"))
MIN_FREE = int(os.environ.get("INKLING_MIN_FREE", "50"))
REQUEST_TIMEOUT = os.environ.get("INKLING_REQUEST_TIMEOUT", "10m")
CACHE_DIR = os.environ.get("INKLING_CACHE_DIR", "")
CACHE_DISK = os.environ.get("INKLING_CACHE_DISK", "16G")
BOOKINGS = HOME / "bookings"
LOGS = HOME / "logs"
SPLASH_ARGV = r"/engine/splash serve-native "
HTTP = build_opener(ProxyHandler({}))
