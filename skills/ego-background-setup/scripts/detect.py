"""Read-only local hints. Never open browsers, profiles or credential stores."""
import json
import os
import platform
import plistlib
import re
import shutil
import subprocess

# Hints only: IDE terminals and child agents may inherit another session's flags.
MARKERS = {
    "Codex": ("CODEX_THREAD_ID", "CODEX_SESSION_ID"),
    "Claude Code": ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"),
    "Cursor": ("CURSOR_AGENT", "CURSOR_TRACE_ID"),
    "OpenCode": ("OPENCODE", "OPENCODE_SESSION_ID"),
    "OpenClaw": ("OPENCLAW_SESSION_ID", "OPENCLAW_AGENT_ID"),
    "WorkBuddy": ("WORKBUDDY_SESSION_ID",),
    "Hermes Agent": ("HERMES_SESSION_ID",),
    "DeepSeek Harness": ("DEEPSEEK_HARNESS_SESSION_ID",),
}

def browser(value):
    key = value.lower().removesuffix(".desktop")
    aliases = {
        "com.google.chrome": "Chrome", "google-chrome": "Chrome",
        "com.microsoft.edgemac": "Edge", "microsoft-edge": "Edge",
        "com.tab-browser.tabbit": "Tabbit", "tabbit": "Tabbit",
        "com.apple.safari": "Safari", "org.mozilla.firefox": "Firefox",
        "firefox": "Firefox", "com.brave.browser": "Brave",
        "brave-browser": "Brave", "company.thebrowser.browser": "Arc",
        "com.vivaldi.vivaldi": "Vivaldi", "com.operasoftware.opera": "Opera",
        "com.citrolabs.ego.lite": "Ego Lite",
    }
    if key in aliases:
        return aliases[key]
    for prefix, name in [('chromehtml','Chrome'), ('msedgehtm','Edge'),
                         ('firefoxurl','Firefox'), ('bravehtml','Brave'),
                         ('tabbithtml','Tabbit'), ('vivaldihtm','Vivaldi')]:
        if re.fullmatch(prefix + r'([-._][a-z0-9_-]+)?', key):
            return name
    return None

def read_handlers(system):
    def run(*args):
        return subprocess.check_output(args, timeout=5, stderr=subprocess.DEVNULL)
    if system == "Darwin":
        data = plistlib.loads(run('/usr/bin/defaults', 'export',
            'com.apple.LaunchServices/com.apple.launchservices.secure', '-'))
        return [(r.get('LSHandlerURLScheme'), r.get('LSHandlerRoleAll'))
                for r in data.get('LSHandlers', []) if isinstance(r, dict)]
    if system == "Windows":
        import winreg
        root = r'Software\Microsoft\Windows\Shell\Associations\UrlAssociations'
        result = []
        for scheme in ('http','https'):
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, root+'\\'+scheme+r'\UserChoice') as k:
                result.append((scheme, winreg.QueryValueEx(k, 'ProgId')[0]))
        return result
    if system == "Linux" and shutil.which("xdg-mime"):
        return [(s, run("xdg-mime","query","default","x-scheme-handler/"+s).decode().strip())
                for s in ('http','https')]
    return []

def detect(system, arch, env, handlers):
    agents = [a for a, keys in MARKERS.items()
              if any(env.get(k, '').lower() not in ('', 'false', '0') for k in keys)]
    if env.get('TERM_PROGRAM','').lower() == 'cursor' and 'Cursor' not in agents:
        agents.append('Cursor')
    defaults = {}
    for scheme in ('http', 'https'):
        ids = {v.lower() for k,v in handlers if k == scheme and isinstance(v,str) and v}
        defaults[scheme] = browser(ids.pop()) if len(ids) == 1 else None
    return dict(os='macOS' if system=='Darwin' else system, arch=arch,
                agent_hints=agents, handlers=defaults,
                browser_hint=defaults['https'] if defaults['http']==defaults['https'] else None,
                check_host=any(env.get(k) for k in ('SSH_CONNECTION','WSL_DISTRO_NAME','CODESPACES','REMOTE_CONTAINERS')))

if __name__ == '__main__':
    system = platform.system()
    try:
        rows = read_handlers(system)
    except (OSError, ValueError, subprocess.SubprocessError, plistlib.InvalidFileException):
        rows = []
    print(json.dumps(detect(system, platform.machine(), os.environ, rows)))
