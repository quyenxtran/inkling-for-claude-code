"""Bookings for inkling-server: one file per job holding its expiry time, so a crashed job cannot hold the Mac."""
import fcntl
import time

AGENT_PREFIX = "agent-"


def book(name, seconds, root):
    root.mkdir(parents=True, exist_ok=True)
    (root / name).write_text(f"{time.time() + seconds:.3f}\n")


def release(name, root):
    (root / name).unlink(missing_ok=True)


def active_bookings(root, now=None):
    """Names booked into the future. Expired files are removed, so a crashed job cannot hold the Mac forever."""
    now = time.time() if now is None else now
    held = []
    for f in sorted(root.glob("*")) if root.is_dir() else []:
        try:
            until = float(f.read_text().strip() or 0)
        except (OSError, ValueError):
            until = 0
        if until > now:
            held.append(f.name)
        else:
            f.unlink(missing_ok=True)
    return held


def book_agent(name, seconds, root, limit):
    """Books a coding agent unless `limit` other agents hold the Mac; renewing your own booking always works."""
    root.mkdir(parents=True, exist_ok=True)
    with open(root.parent / "bookings.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        others = [b for b in active_bookings(root) if b.startswith(AGENT_PREFIX) and b != name]
        if len(others) >= limit:
            return False
        book(name, seconds, root)
        return True
