#!/usr/bin/env python3
"""Read-only inventory of this computer's AI setup, for the Token Reporter skill.

Prints one JSON object to stdout. It records NAMES and VERSIONS only: which AI
apps, command-line tools, editor extensions, MCP servers, skills and local
models exist, which models are configured, and which AI libraries the current
project uses. It never prints the value of an API key, token or environment
variable (only whether a well-known key name is set), never reads file
contents beyond those names, and never sends anything anywhere.

It also records the machine's broad capability (chip, memory, GPU and its
memory), so suggestions can skip models it cannot run, and the versions of
the AI libraries a project pins, so an update or a security notice can be
matched.

Usage: python3 scan_setup.py [project_dir]
"""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()


def run(cmd, timeout=6):
    """First line of a command's output, or None."""
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        out = subprocess.run([exe] + cmd[1:], capture_output=True, text=True, timeout=timeout)
        text = (out.stdout or out.stderr or "").strip()
        return text.splitlines()[0][:120] if text else ""
    except Exception:
        return None


def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def names_in(path, only_dirs=True):
    p = Path(path)
    if not p.is_dir():
        return []
    try:
        return sorted(x.name for x in p.iterdir() if (x.is_dir() or not only_dirs) and not x.name.startswith("."))
    except Exception:
        return []


def mcp_names(obj):
    if isinstance(obj, dict):
        servers = obj.get("mcpServers") or obj.get("servers") or {}
        if isinstance(servers, dict):
            return sorted(servers.keys())
    return []


def toml_lookup(path):
    """The bits of a Codex config.toml we need, without a TOML library."""
    out = {"model": None, "mcp_servers": []}
    try:
        text = Path(path).read_text(encoding="utf-8")
    except Exception:
        return out
    m = re.search(r'^\s*model\s*=\s*"([^"]+)"', text, re.M)
    if m:
        out["model"] = m.group(1)
    out["mcp_servers"] = sorted(set(re.findall(r'^\s*\[mcp_servers\.([A-Za-z0-9_.-]+)\]', text, re.M)))
    return out


def claude_code():
    info = {"version": run(["claude", "--version"])}
    settings = load_json(HOME / ".claude" / "settings.json") or {}
    info["model"] = settings.get("model")
    plugins = settings.get("enabledPlugins")
    info["plugins"] = sorted(k for k, v in plugins.items() if v) if isinstance(plugins, dict) else []
    info["skills"] = names_in(HOME / ".claude" / "skills")
    info["agents"] = [n[:-3] for n in names_in(HOME / ".claude" / "agents", only_dirs=False) if n.endswith(".md")]
    state = load_json(HOME / ".claude.json") or {}
    servers = set(mcp_names(state))
    for proj in (state.get("projects") or {}).values():
        servers.update(mcp_names(proj))
    info["mcp_servers"] = sorted(servers)
    present = info["version"] is not None or (HOME / ".claude").is_dir()
    return info if present else None


def codex():
    cfg = toml_lookup(HOME / ".codex" / "config.toml")
    info = {"version": run(["codex", "--version"]), "model": cfg["model"], "mcp_servers": cfg["mcp_servers"],
            "skills": sorted(set(names_in(HOME / ".codex" / "skills") + names_in(HOME / ".agents" / "skills")))}
    return info if info["version"] is not None or (HOME / ".codex").is_dir() else None


def gemini():
    settings = load_json(HOME / ".gemini" / "settings.json") or {}
    info = {"version": run(["gemini", "--version"]), "mcp_servers": mcp_names(settings),
            "skills": names_in(HOME / ".gemini" / "skills")}
    return info if info["version"] is not None or (HOME / ".gemini").is_dir() else None


def cursor():
    d = HOME / ".cursor"
    if not d.is_dir():
        return None
    return {"mcp_servers": mcp_names(load_json(d / "mcp.json")), "rules_or_skills": names_in(d / "skills")}


AI_EXT = re.compile(r"copilot|continue|cline|roo|codeium|windsurf|claude|anthropic|openai|chatgpt|tabnine|cody|gemini|kilo|aider|supermaven|amazon-q|codewhisperer", re.I)


def editor_extensions():
    found = set()
    for d in [HOME / ".vscode" / "extensions", HOME / ".vscode-insiders" / "extensions", HOME / ".cursor" / "extensions", HOME / ".windsurf" / "extensions"]:
        for n in names_in(d):
            base = re.sub(r"-\d+(\.\d+)*.*$", "", n)
            if AI_EXT.search(base):
                found.add(base)
    return sorted(found)


AI_APPS = ["ChatGPT", "Claude", "Cursor", "Windsurf", "Zed", "Ollama", "LM Studio", "Msty", "Jan", "Raycast", "Perplexity",
           "Superwhisper", "MacWhisper", "Wispr Flow", "Granola", "Notion", "Warp", "GitHub Copilot", "Codex", "Gemini", "Comet"]


def apps():
    found = []
    roots = []
    if sys.platform == "darwin":
        roots = [Path("/Applications"), HOME / "Applications"]
    elif os.name == "nt":
        roots = [Path(os.environ.get("LOCALAPPDATA", "")) / "Programs", Path(os.environ.get("ProgramFiles", ""))]
    for root in roots:
        for n in names_in(root, only_dirs=False):
            stem = n[:-4] if n.endswith(".app") else n
            if any(stem.lower() == a.lower() for a in AI_APPS):
                found.append(stem)
    return sorted(set(found))


CLIS = [("claude", ["--version"]), ("codex", ["--version"]), ("gemini", ["--version"]), ("aider", ["--version"]),
        ("ollama", ["--version"]), ("lms", ["version"]), ("llm", ["--version"]), ("gh", ["--version"]), ("opencode", ["--version"]),
        ("goose", ["--version"]), ("amp", ["--version"]), ("cursor-agent", ["--version"]), ("uv", ["--version"]),
        ("node", ["--version"]), ("python3", ["--version"]), ("docker", ["--version"])]


def clis():
    out = {}
    for name, args in CLIS:
        v = run([name] + args)
        if v is not None:
            out[name] = v
    return out


def local_models():
    out = {}
    if shutil.which("ollama"):
        try:
            res = subprocess.run(["ollama", "list"], capture_output=True, text=True, timeout=6)
            out["ollama"] = [l.split()[0] for l in res.stdout.splitlines()[1:] if l.strip()][:40]
        except Exception:
            pass
    lms = HOME / ".lmstudio" / "models"
    if lms.is_dir():
        out["lm_studio"] = [f"{a}/{b}" for a in names_in(lms) for b in names_in(lms / a)][:40]
    return out


KEY_NAMES = ["ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY", "MISTRAL_API_KEY", "GROQ_API_KEY",
             "OPENROUTER_API_KEY", "TOGETHER_API_KEY", "FIREWORKS_API_KEY", "DEEPSEEK_API_KEY", "XAI_API_KEY", "PERPLEXITY_API_KEY",
             "HF_TOKEN", "HUGGING_FACE_HUB_TOKEN", "ELEVENLABS_API_KEY", "REPLICATE_API_TOKEN", "AWS_BEDROCK_MODEL", "AZURE_OPENAI_ENDPOINT"]

AI_LIBS = re.compile(r"^(anthropic|@anthropic-ai/[\w-]+|openai|@openai/[\w-]+|langchain[\w-]*|@langchain/[\w-]+|llama[-_]?index[\w-]*|ai|@ai-sdk/[\w-]+|"
                     r"transformers|torch|vllm|sentence-transformers|litellm|instructor|dspy[\w-]*|crewai|autogen[\w-]*|pydantic-ai|"
                     r"google-genai|google-generativeai|@google/genai|mistralai|cohere|groq|ollama|chromadb|pinecone[\w-]*|"
                     r"qdrant-client|weaviate-client|langgraph|@langchain/langgraph|mcp|@modelcontextprotocol/[\w-]+|fastmcp|"
                     r"claude-agent-sdk|@anthropic-ai/claude-agent-sdk|openai-agents|smolagents|haystack-ai|guidance|outlines)$", re.I)

EXT_LANG = {".py": "Python", ".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript",
            ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin", ".rb": "Ruby", ".php": "PHP", ".cs": "C#",
            ".swift": "Swift", ".cpp": "C++", ".c": "C", ".ipynb": "Jupyter", ".sql": "SQL", ".r": "R", ".scala": "Scala", ".dart": "Dart"}
SKIP_DIRS = {"node_modules", ".git", ".venv", "venv", "dist", "build", "__pycache__", ".next", "target", ".cache"}


def hardware():
    """Chip, memory and GPU, so a suggestion can say whether a model fits."""
    out = {"arch": platform.machine()}
    system = platform.system()
    try:
        if system == "Darwin":
            mem = run(["sysctl", "-n", "hw.memsize"])
            if mem and mem.isdigit():
                out["ram_gb"] = round(int(mem) / 2**30)
            chip = run(["sysctl", "-n", "machdep.cpu.brand_string"])
            if chip:
                out["chip"] = chip
            if platform.machine() == "arm64" and out.get("ram_gb"):
                # Apple silicon: the GPU shares memory with the CPU.
                out["gpu"] = "Apple silicon (unified memory)"
                out["gpu_memory_gb"] = out["ram_gb"]
        elif system == "Linux":
            with open("/proc/meminfo", encoding="utf-8") as f:
                m = re.search(r"MemTotal:\s+(\d+) kB", f.read())
                if m:
                    out["ram_gb"] = round(int(m.group(1)) / 2**20)
        elif system == "Windows":
            mem = run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"])
            if mem and mem.strip().isdigit():
                out["ram_gb"] = round(int(mem.strip()) / 2**30)
    except Exception:
        pass
    smi = run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
    if smi:
        gpus = []
        for line in smi.splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == 2 and parts[1].isdigit():
                gpus.append({"name": parts[0], "memory_gb": round(int(parts[1]) / 1024)})
        if gpus:
            out["nvidia_gpus"] = gpus
            out["gpu_memory_gb"] = max(g["memory_gb"] for g in gpus)
    return out


def project(root):
    root = Path(root).resolve()
    if not root.is_dir() or root == HOME:
        return None
    langs = {}
    seen = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for f in filenames:
            lang = EXT_LANG.get(Path(f).suffix.lower())
            if lang:
                langs[lang] = langs.get(lang, 0) + 1
            seen += 1
        if seen > 20000:
            break
    # Library name -> version as the project pins it ("" when not pinned).
    libs = {}
    pkg = load_json(root / "package.json") or {}
    for k in ("dependencies", "devDependencies"):
        for name, ver in (pkg.get(k) or {}).items():
            if AI_LIBS.match(name):
                libs[name] = str(ver)
    for req in ["requirements.txt", "pyproject.toml", "Pipfile"]:
        try:
            text = (root / req).read_text(encoding="utf-8")
        except Exception:
            continue
        for m in re.finditer(r'^[\s"\']*([A-Za-z0-9_.@/-]+)\s*([=<>~!]=?\s*[0-9][0-9A-Za-z.*]*)?', text, re.M):
            if AI_LIBS.match(m.group(1)):
                libs.setdefault(m.group(1).lower(), (m.group(2) or "").replace(" ", ""))
    return {
        "name": root.name,
        "languages": dict(sorted(langs.items(), key=lambda kv: -kv[1])[:6]),
        "ai_libraries": dict(sorted(libs.items())),
        "mcp_servers": mcp_names(load_json(root / ".mcp.json")),
        "has": [n for n in ["CLAUDE.md", "AGENTS.md", "GEMINI.md", ".cursorrules", ".github/copilot-instructions.md"] if (root / n).exists()],
        "project_skills": names_in(root / ".claude" / "skills") + names_in(root / ".agents" / "skills"),
    }


def main():
    proj_dir = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    report = {
        "scanner": "token-reporter scan_setup v2",
        "os": f"{platform.system()} {platform.release()}",
        "hardware": hardware(),
        "apps": apps(),
        "clis": clis(),
        "claude_code": claude_code(),
        "codex": codex(),
        "gemini_cli": gemini(),
        "cursor": cursor(),
        "editor_ai_extensions": editor_extensions(),
        "local_models": local_models(),
        "api_keys_set": [k for k in KEY_NAMES if os.environ.get(k)],
        "project": project(proj_dir),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
