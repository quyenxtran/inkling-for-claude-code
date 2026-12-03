"""Starting, finding and stopping Splash for inkling-server."""
import os
import re
import signal
import subprocess
import time

from inkling_bookings import active_bookings
from inkling_config import (BOOKINGS, CACHE_DIR, CACHE_DISK, CONTEXT, DRAFT, HTTP, LOGS, MIN_FREE, MODEL, PORT,
                            REQUEST_TIMEOUT, SLOTS, SPLASH, SPLASH_ARGV)


class Busy(Exception):
    pass


def server_cmd():
    cmd = [str(SPLASH), "serve", "--model", "local/inkling-2-mini", "--model-dir", str(MODEL),
           "--served-model-name", "inkling-2-mini", "--port", str(PORT), "--language-only", "--no-webui", "--offline",
           "--max-context", CONTEXT, "--max-concurrent-requests", str(SLOTS), "--request-timeout", REQUEST_TIMEOUT]
    if DRAFT.is_dir():
        cmd += ["--draft-model", str(DRAFT)]
    if CACHE_DIR:
        cmd += ["--persistent-cache", "--cache-dir", CACHE_DIR, "--max-cache-disk", CACHE_DISK]
    return cmd


def memory_free_percent():
    try:
        out = subprocess.run(["/usr/bin/memory_pressure"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = re.search(r"free percentage:\s*(\d+)%", out)
    return int(m.group(1)) if m else None


def splash_pids():
    out = subprocess.run(["/usr/bin/pgrep", "-f", SPLASH_ARGV], capture_output=True, text=True).stdout
    return sorted(int(p) for p in out.split())


def listener_pids(port=PORT):
    out = subprocess.run(["/usr/sbin/lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"], capture_output=True, text=True).stdout
    return [int(p) for p in out.split()]


def ready(port=PORT):
    try:
        with HTTP.open(f"http://127.0.0.1:{port}/ready", timeout=2) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False


def wait_ready(proc=None, timeout=300):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout and (proc is None or proc.poll() is None):
        if ready():
            return True
        if proc is None and not splash_pids():
            return False
        time.sleep(0.5)
    return False


def ensure_up(log_path):
    """Returns 'shared' for a running server or 'started'; raises Busy or RuntimeError."""
    if ready():
        return "shared"
    if splash_pids():
        if wait_ready():
            return "shared"
        raise Busy("another Splash is running on this Mac but not on this port")
    free = memory_free_percent()
    if free is None or free < MIN_FREE:
        raise Busy(f"short on memory ({free if free is not None else '?'}% free, needs {MIN_FREE}%)")
    LOGS.mkdir(parents=True, exist_ok=True)
    with open(log_path, "wb") as out:
        proc = subprocess.Popen(server_cmd(), stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                start_new_session=True)
    if wait_ready(proc):
        return "started"
    stop_pids([proc.pid])
    raise RuntimeError(f"Splash did not start; see {log_path}")


def stop_pids(pids):
    for pid in pids:
        try:
            os.killpg(pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
    t0 = time.monotonic()
    while pids and (ready() or splash_pids()) and time.monotonic() - t0 < 30:
        time.sleep(0.5)


def stop_unbooked():
    if active_bookings(BOOKINGS):
        return False
    pids = listener_pids()
    stop_pids(pids)
    return bool(pids)
