import os
import subprocess
import sys

from harness_util import TOOLS, cases, git_repo, run


def check_ink_replace_swaps_text_and_reports_misses(tmp_path):
    repo = git_repo(tmp_path)
    out = run("ink-replace", ["Old title", "New title", "missing", "x", "--", "a.ts"], repo)
    assert (repo / "a.ts").read_text() == "export const title = 'New title'\n"
    assert out.stdout == "a.ts: 1x pair 1\npair 2 matched nowhere: 'missing'\n"
    assert out.returncode == 1


def check_ink_guard_flags_added_lines_only(tmp_path):
    repo = git_repo(tmp_path)
    (repo / "a.ts").write_text("export const title = 'Old title'\nconst x = y as Foo // note\n")
    (repo / "b.test.ts").write_text("// @vitest-environment jsdom\nit.only('x', () => {})\n")
    out = run("ink-guard", [], repo)
    assert out.stdout.splitlines() == [
        "a.ts:2: comment: const x = y as Foo // note",
        "a.ts:2: type assertion (only `as const` allowed): const x = y as Foo // note",
        "b.test.ts:2: focused or skipped test: it.only('x', () => {})",
        "ink-guard: 3 problems in 2 changed files",
    ]
    assert out.returncode == 1


def check_ink_guard_ignores_unreadable_untracked_files(tmp_path):
    repo = git_repo(tmp_path)
    locked = repo / ".bash_profile"
    locked.write_text("x")
    locked.chmod(0)
    out = run("ink-guard", [], repo)
    assert out.stdout == "ink-guard: 0 problems in 0 changed files\n"
    assert out.returncode == 0


def check_ink_guard_skip_and_limits(tmp_path):
    repo = git_repo(tmp_path)
    (repo / "a.ts").write_text("export const title = 'Old title'\n" + "export const n = 1\n" * 5)
    out = run("ink-guard", [], repo, INK_MAX_LINES="3", INK_GUARD_SKIP="comment")
    assert out.stdout.splitlines() == ["a.ts: 6 lines, over 3 and grew", "ink-guard: 1 problems in 1 changed files"]


def check_ink_brief_text_mode_lists_asserting_tests(tmp_path):
    repo = git_repo(tmp_path)
    (repo / "a.test.ts").write_text("import { title } from './a'\nit('t', () => expect(title).toBe('Old title'))\n")
    (repo / "issue.txt").write_text("The title is wrong.")
    out = subprocess.run([sys.executable, str(TOOLS / "ink-brief"), str(repo), str(repo / "issue.txt"), "Rename it", "a.ts"],
                         capture_output=True, text=True, env={**os.environ, "BRIEF_GREP": "Old title"})
    assert "### a.ts (1 of 400 lines, 33 of 5000 bytes)" in out.stdout
    assert "a.test.ts:2\n   1 import { title } from './a'\n   2 it('t', () => expect(title).toBe('Old title'))" in out.stdout
    assert "`ink-replace 'old text' 'new text' ['old 2' 'new 2' ...] -- a.test.ts`" in out.stdout
    assert "## Template test (the smallest listed test): a.test.ts" in out.stdout


ToolTests = cases(globals())
