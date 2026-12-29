"""Tests for check-directory-policy.py — run: python3 .github/scripts/test_check_directory_policy.py

The versions the directory refused are the fixtures: the check must fail on each one for the reason
the portal gave. They are read from this repository's history, so a shallow clone fails the tests.
"""
import importlib.util
import io
import pathlib
import subprocess
import tarfile
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_directory_policy", HERE / "check-directory-policy.py")
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)


def refused(commit):
	"""Every match in the plugin as it was at a commit, with no exceptions."""
	tar = subprocess.run(["git", "archive", commit, "compounder"], cwd=policy.ROOT, capture_output=True, check=True).stdout
	with tempfile.TemporaryDirectory() as d:
		tarfile.open(fileobj=io.BytesIO(tar)).extractall(d, filter="data")
		return policy.check(pathlib.Path(d, "compounder"))


def rules_for(text):
	return {rule for _, _, rule, _ in policy.check_text("skills/x/SKILL.md", text)}


class RefusedVersions(unittest.TestCase):
	def test_2_7_4_hook_script_and_frontmatter_key(self):
		found = {(name, rule, match) for name, _, rule, match in refused("21073db")}
		self.assertIn(("hooks/hooks.json", "files", "hook"), found)
		self.assertIn(("scripts/btw-hook.sh", "files", "starts with #!"), found)
		self.assertIn(("scripts/dispatch-cost.py", "files", "type not accepted"), found)
		self.assertIn(("skills/work-fork/SKILL.md", "frontmatter", "agent"), found)

	def test_2_7_5_name(self):
		self.assertIn("identity", {rule for _, _, rule, _ in refused("deec739")})

	def test_3_0_0_names_the_five_files_the_portal_listed(self):
		listed = {"CHANGELOG.md", "README.md", "agents/tests-reviewer.md", "skills/compound/SKILL.md", "skills/guardrails/SKILL.md"}
		agent_files = sorted({name for name, _, rule, _ in refused("b6ec1fa") if rule == "agent-file"})
		self.assertEqual(set(agent_files[:5]), listed)

	def test_3_0_1_matches_only_the_four_files_the_portal_listed(self):
		listed = {"README.md", "skills/compound/SKILL.md", "skills/guardrails/SKILL.md", "skills/guardrails/reference.md"}
		self.assertEqual({name for name, _, _, _ in refused("583f554")}, listed)


class TextRules(unittest.TestCase):
	# The examples the portal gives in its findings, and their neighbours.
	FLAGGED = {
		"run npm test": "package-manager",
		"npm install left-pad": "install-step",
		"/plugin marketplace add a/b": "install-step",
		"curl https://example.com": "shell-command",
		"gh pr create": "shell-command",
		"send $TOKEN": "variable",
		"read ${HOME}/x": "variable",
		"edit .mcp.json": "settings-file",
		"edit .claude/settings.local.json": "settings-file",
		"set ANTHROPIC_API_KEY": "credential",
		"a SessionStart entry": "hook",
		"write it to CLAUDE.md": "agent-file",
		"write it to AGENTS.md": "agent-file",
		"pass --allowedTools": "claude-option",
		"run claude -p": "starts-agent",
		"use ${user_config.name}": "user-config",
		"it&#39;s": "character-code",
		"read window.top": "address-like-code",
		"[text](a target)": "link",
	}
	# Text in skills the directory read and did not list on 2026-12-17, or plain English.
	ALLOWED = [
		"Input: `$ARGUMENTS`", "`${CLAUDE_PLUGIN_ROOT}/skills/council/avatars/`", "`git log` of the area",
		"dispatch 1 `researcher`", "gives the user the hooks for asides", "read `CONCEPTS.md`",
		"[text](https://example.com)", "bundled avatars", "a pipeline", "the project's instructions",
	]

	def test_flagged(self):
		for text, rule in self.FLAGGED.items():
			with self.subTest(text):
				self.assertIn(rule, rules_for(text))

	def test_allowed(self):
		for text in self.ALLOWED:
			with self.subTest(text):
				self.assertEqual(rules_for(text), set())


class Exceptions(unittest.TestCase):
	FOUND = [("a.md", 1, "agent-file", "CLAUDE.md")]

	def test_covers_only_its_file_rule_and_text(self):
		entry = {"file": "a.md", "rules": ["agent-file"], "text": ["CLAUDE.md"], "reason": "x"}
		self.assertEqual(policy.split_exceptions(self.FOUND, [entry]), ([], self.FOUND, []))
		for change in ({"file": "b.md"}, {"rules": ["hook"]}, {"text": ["AGENTS.md"]}):
			with self.subTest(change):
				problems, _, stale = policy.split_exceptions(self.FOUND, [{**entry, **change}])
				self.assertEqual(problems, self.FOUND)
				self.assertTrue(stale)


if __name__ == "__main__":
	unittest.main()
