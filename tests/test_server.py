from harness_util import cases

import inkling_bookings as bookings
import inkling_splash as splash


def check_expired_bookings_are_dropped(tmp_path):
    bookings.book("old", -1, tmp_path)
    bookings.book("new", 60, tmp_path)
    assert bookings.active_bookings(tmp_path) == ["new"]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["new"]


def check_agent_cap_counts_other_agents_only(tmp_path):
    root = tmp_path / "bookings"
    assert bookings.book_agent("agent-a", 60, root, 2)
    assert bookings.book_agent("agent-b", 60, root, 2)
    bookings.book("nightly-job", 60, root)
    assert not bookings.book_agent("agent-c", 60, root, 2)
    assert bookings.book_agent("agent-a", 60, root, 2)
    assert bookings.active_bookings(root) == ["agent-a", "agent-b", "nightly-job"]


def check_server_cmd_adds_cache_flags_only_when_set(tmp_path):
    old = splash.CACHE_DIR
    try:
        splash.CACHE_DIR = ""
        assert "--persistent-cache" not in splash.server_cmd()
        splash.CACHE_DIR = "/tmp/kv"
        assert splash.server_cmd()[-5:] == ["--persistent-cache", "--cache-dir", "/tmp/kv", "--max-cache-disk", "16G"]
    finally:
        splash.CACHE_DIR = old


ServerTests = cases(globals())
