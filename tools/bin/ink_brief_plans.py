"""Step plans and the template test for ink-brief."""


def code_plan(calls, listed):
    files = " ".join(listed) or "<test files>"
    return (f"## Plan (at most {calls} tool calls)\n"
            "1. Write the failing test with Write, reusing the helpers above.\n"
            "2. Run it: `ink-test <new test>`. See it fail.\n"
            "3. Make every text change in ONE Bash call, code and tests together, without Read or Edit first:\n"
            f"   `ink-replace 'old text' 'new text' ['old 2' 'new 2' ...] -- <code files> {files}`\n"
            "   Use Edit only for larger rewrites.\n"
            "4. `ink-check <new test> <changed tests>`. Fix anything it reports, then stop.")


def text_plan(listed, code):
    tests = " ".join(listed)
    return ("## Plan (text change: at most 6 tool calls)\n"
            "The tests listed above already assert the current text, so they are your failing test.\n"
            "1. One Bash call: change the expected text in the TESTS first, with ink-replace and no Read or Edit:\n"
            f"   `ink-replace 'old text' 'new text' ['old 2' 'new 2' ...] -- {tests}`\n"
            "2. Only if the task needs a check no test has yet: Read the template test below, then add one short test\n"
            "   with Edit. Assert literal output.\n"
            f"3. `ink-test {tests}`: they must FAIL now, because the code still has the old text.\n"
            "4. One Bash call: apply the same pairs, plus any prop swaps, to the code:\n"
            f"   `ink-replace ... -- {' '.join(code)}`\n"
            "   A prop change is a text swap too, with enough surrounding text to be unique.\n"
            f"5. `ink-check {tests}`. Fix anything it reports, then stop.")


def template(listed, root):
    if not listed:
        return []
    small = min(listed, key=lambda t: len((root / t).read_text(errors="replace").splitlines()))
    lines = (root / small).read_text(errors="replace").splitlines()
    if len(lines) > 60:
        return []
    body = "\n".join(f"{i:4} {l}" for i, l in enumerate(lines, 1))
    return ["", f"## Template test (the smallest listed test): {small}", "```", body, "```"]
