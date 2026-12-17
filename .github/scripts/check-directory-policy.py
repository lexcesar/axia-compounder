#!/usr/bin/env python3
"""Fail on what the plugin directory has refused from this plugin, before it is submitted.

Usage:
  check-directory-policy.py [--no-exceptions] [PLUGIN_DIR]   default: compounder/ of this repository

`claude plugin validate` and the portal's Validate pass versions that the directory refuses after
submission (see "Refusals so far" in .github/RELEASING.md). This covers those refusals:
  identity      the name, display name and author the directory accepted
  files         hooks, file types, #! files, package manager configuration, UTF-8
  frontmatter   keys the directory has accepted from this plugin
  text          commands, package managers, variables, settings, credential and agent file names,
                hooks, Claude Code options, character codes, address-like code, links

The directory's word list is not public: the text rules come from what the portal says it flags.
A match the plugin needs goes in .github/directory-exceptions.json with its reason, and belongs in
the appeal. An exception that matches nothing fails too, so the list cannot go stale.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXCEPTIONS = ROOT / ".github" / "directory-exceptions.json"

# Changing one of these reopens the name check; before anything is live, the name cannot change at all.
IDENTITY = {"name": "axia-compounder", "displayName": "lexcesar/axia-compounder", "author": "Alexander Cesar + Claude Fable 5"}

TEXT_TYPES = {".md", ".txt", ".json", ".yaml", ".yml"}
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
BARE_NAMES = {"license", "readme", ".gitignore"}
PACKAGE_FILES = {"package.json", "package-lock.json", "npm-shrinkwrap.json", "pnpm-workspace.yaml", "pnpm-lock.yaml",
	".npmrc", "bunfig.toml", "uv.toml", "pyproject.toml", "requirements.txt"}

FRONTMATTER_KEYS = {"name", "description", "argument-hint", "disable-model-invocation", "tools", "model"}

# Substituted by Claude Code; versions that carried them in skills were not flagged for it.
ALLOWED_VARIABLES = r"ARGUMENTS\b|\{CLAUDE_PLUGIN_ROOT\}"
MANAGERS = r"npm|npx|pnpm|yarn|bunx?|deno|pip3?|pipx|uvx?|brew|homebrew|cargo|apt|apt-get|conda"

TEXT_RULES = {
	"install-step": r"/plugin\s+(?:marketplace|install)\b|\b(?:" + MANAGERS + r"|gem|poetry)\s+(?:install|add)\b",
	"package-manager": r"(?<![\w./-])(?:" + MANAGERS + r")(?![\w-])|\b(?:package(?:-lock)?\.json|requirements\.txt|pyproject\.toml|\.npmrc)\b",
	"shell-command": r"(?<![\w-])(?:curl|wget|sudo|chmod|eval)\s+\S+|\brm\s+-\w+|\bgit\s+(?:push|pull|fetch|clone)\b|\bgh\s+(?:pr|api|repo|auth|run|issue|release)\b"
		r"|\b(?:python3?|node|bash|sh|zsh)\s+(?:-\w+|[\w./-]*/[\w./-]+)(?:\s|\b)|```(?:bash|sh|shell|zsh|console)\b|\"command\":",
	"variable": r"\$(?!" + ALLOWED_VARIABLES + r")(?:[A-Z][A-Z0-9_]+|\{[^}\s]+\}|\([^)]*\))",
	"settings-file": r"\.claude/settings(?:\.local)?\.json|\.mcp\.json|\b(?:settings(?:\.local)?|hooks)\.json\b|(?<!\w)\.env\b|(?<!\w)\.netrc\b|\bcredentials\.json\b|\.claude-plugin/|~/\.claude\b",
	"credential": r"\b[A-Z][A-Z0-9]*_(?:API_KEY|TOKEN|SECRET|PASSWORD)\b",
	"agent-file": r"\b(?:CLAUDE(?:\.local)?|AGENTS|GEMINI|MEMORY)\.md\b|\.cursorrules\b",
	"hook": r"\b(?:SessionStart|SessionEnd|PreToolUse|PostToolUse|UserPromptSubmit|SubagentStart|SubagentStop|PreCompact|PermissionRequest)\b|\"hooks\":",
	"claude-option": r"--(?:allowed-?[tT]ools|disallowed-?[tT]ools|dangerously-[\w-]+|permission-mode|mcp-config|plugin-dir|append-system-prompt|settings|marketplace)\b",
	"starts-agent": r"\bclaude\s+(?:-p|--\w[\w-]*)|\b(?:codex\s+exec|gemini\s+-p|cursor-agent)\b",
	"user-config": r"\$\{user_config\.[^}]*\}",
	"character-code": r"&(?:#\d+|#x[0-9a-fA-F]+|[a-z]{2,8});",
	"address-like-code": r"\b(?:window|document)\.[a-z]\w*|\b[A-Za-z_]\w*\.(?:top|map|name|link|app|dev|io|zip|next)\b(?!\.?\w*/)",
	"link": r"\]\((?:[^)\s]*\s[^)]*|<[^)]*)\)|\]\[[^\]]*\]|^\s*\[[^\]]+\]:\s|<a\s|<https?:",
}
TEXT_RULES = {rule: re.compile(pattern, re.M) for rule, pattern in TEXT_RULES.items()}


def check_identity(plugin):
	manifest = json.loads((plugin / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
	found = {"name": manifest.get("name"), "displayName": manifest.get("displayName"), "author": (manifest.get("author") or {}).get("name")}
	for key, accepted in IDENTITY.items():
		if found[key] != accepted:
			yield ".claude-plugin/plugin.json", 1, "identity", f"{key} is {found[key]!r}, the directory accepted {accepted!r}"
	for key in ("hooks", "mcpServers", "lspServers"):
		if key in manifest:
			yield ".claude-plugin/plugin.json", 1, "files", f"declares {key}"


def check_file(name, path):
	"""Yield problems with the file itself."""
	data = path.read_bytes()
	suffix = path.suffix.lower()
	if "hooks" in pathlib.PurePath(name).parts[:-1]:
		yield name, 1, "files", "hook"
	if path.name.lower() in PACKAGE_FILES:
		yield name, 1, "files", "package manager configuration"
	if suffix not in TEXT_TYPES | IMAGE_TYPES and path.name.lower() not in BARE_NAMES:
		yield name, 1, "files", "type not accepted"
	if data.startswith(b"#!"):
		yield name, 1, "files", "starts with #!"
	if suffix not in IMAGE_TYPES:
		try:
			if "\0" in data.decode("utf-8"):
				yield name, 1, "files", "has a NUL byte"
		except UnicodeDecodeError:
			yield name, 1, "files", "is not UTF-8"


def check_frontmatter(name, text):
	if not name.startswith(("skills/", "agents/", "commands/")) or not text.startswith("---\n"):
		return
	block = text[4:].split("\n---", 1)[0]
	for n, line in enumerate(block.split("\n"), 2):
		key = re.match(r"([\w-]+):", line)
		if key and key.group(1) not in FRONTMATTER_KEYS:
			yield name, n, "frontmatter", key.group(1)


def check_text(name, text):
	for rule, pattern in TEXT_RULES.items():
		for m in pattern.finditer(text):
			yield name, text.count("\n", 0, m.start()) + 1, rule, " ".join(m.group(0).split())


def check(plugin):
	found = list(check_identity(plugin))
	for path in sorted(p for p in plugin.rglob("*") if p.is_file()):
		name = path.relative_to(plugin).as_posix()
		found.extend(check_file(name, path))
		if path.suffix.lower() not in IMAGE_TYPES:
			text = path.read_text(encoding="utf-8", errors="replace")
			found.extend(check_frontmatter(name, text))
			found.extend(check_text(name, text))
	return found


def split_exceptions(found, exceptions):
	"""Return the problems no exception covers, the covered ones, and the exceptions that match nothing."""
	covered, used = [], set()
	open_problems = []
	for problem in found:
		name, _, rule, match = problem
		for i, e in enumerate(exceptions):
			if e["file"] == name and rule in e["rules"] and match in e["text"]:
				used.add((i, "rule", rule))
				used.add((i, "text", match))
				covered.append(problem)
				break
		else:
			open_problems.append(problem)
	stale = [f"{e['file']}: {kind} {value!r}" for i, e in enumerate(exceptions)
		for kind, values in (("rule", e["rules"]), ("text", e["text"])) for value in values if (i, kind, value) not in used]
	return open_problems, covered, stale


def main(argv):
	args = [a for a in argv[1:] if a != "--no-exceptions"]
	if len(args) > 1 or any(a.startswith("-") for a in args):
		print(__doc__, file=sys.stderr)
		return 2
	plugin = pathlib.Path(args[0]) if args else ROOT / "compounder"
	exceptions = [] if "--no-exceptions" in argv else json.loads(EXCEPTIONS.read_text(encoding="utf-8"))
	if any(not e.get("reason", "").strip() for e in exceptions):
		print(f"::error::{EXCEPTIONS.name}: every exception needs a reason")
		return 1
	problems, covered, stale = split_exceptions(check(plugin), exceptions)
	for name, line, rule, match in problems:
		print(f"{name}:{line}: {rule}: {match}")
	if problems:
		files = sorted({p[0] for p in problems})
		print(f"::error::the plugin directory refuses this from community plugins: {len(problems)} matches in {len(files)} files ({', '.join(files)})")
	for s in stale:
		print(f"::error::exception matches nothing, remove it: {s}")
	if problems or stale:
		return 1
	print(f"nothing outside the exceptions; {len(covered)} matches in {len({c[0] for c in covered})} files are covered and belong in the appeal")
	return 0


if __name__ == "__main__":
	sys.exit(main(sys.argv))
