"""Add the Song Celadon & Jade (青瓷翡翠) color scheme and CCR Code profile tab to Windows Terminal.

Safe & idempotent: preserves all existing profiles/schemes and never stores secrets.
"""
import glob
import json
import os
import sys

SCHEME_NAME = "Song Celadon & Jade"
PROFILE_GUID = "{c31ad090-7ade-4c0d-8e91-be71ce000001}"

SCHEME = {
    "name": SCHEME_NAME,
    "background": "#071714",
    "foreground": "#edf5f0",
    "cursorColor": "#d4af37",
    "selectionBackground": "#163a31",
    "black": "#0d2621",
    "red": "#e05a47",
    "green": "#2ec27e",
    "yellow": "#d4af37",
    "blue": "#5ca4a9",
    "purple": "#c98bb9",
    "cyan": "#8fd3b8",
    "white": "#d8e6df",
    "brightBlack": "#496b62",
    "brightRed": "#f07664",
    "brightGreen": "#57d99a",
    "brightYellow": "#ecd06b",
    "brightBlue": "#7ec4c9",
    "brightPurple": "#deb0d1",
    "brightCyan": "#b3e5cf",
    "brightWhite": "#f7fbf8",
}

PROFILE = {
    "guid": PROFILE_GUID,
    "name": "青瓷 DeepInfra · CCR Code",
    "commandline": "pwsh.exe -NoExit -Command \"ccr code\"",
    "startingDirectory": "%USERPROFILE%",
    "colorScheme": SCHEME_NAME,
    "tabColor": "#1a854e",
    "tabTitle": "🐉 青瓷 · DEEPINFRA",
    "hidden": False,
}


def find_wt_settings() -> list[str]:
    local_app = os.environ.get("LOCALAPPDATA", "")
    if not local_app:
        return []
    patterns = [
        os.path.join(local_app, "Packages", "Microsoft.WindowsTerminal*", "LocalState", "settings.json"),
        os.path.join(local_app, "Microsoft", "Windows Terminal", "settings.json"),
    ]
    found = []
    for pat in patterns:
        for p in glob.glob(pat):
            if os.path.isfile(p) and p not in found:
                found.append(p)
    return found


def patch_settings(path: str) -> None:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    schemes = data.setdefault("schemes", [])
    schemes = [s for s in schemes if s.get("name") != SCHEME_NAME]
    schemes.append(SCHEME)
    data["schemes"] = schemes

    profiles_list = data.setdefault("profiles", {}).setdefault("list", [])
    updated = False
    for i, prof in enumerate(profiles_list):
        if prof.get("guid", "").lower() == PROFILE_GUID.lower() or prof.get("name") == PROFILE["name"]:
            profiles_list[i] = {**prof, **PROFILE}
            updated = True
            break
    if not updated:
        profiles_list.append(PROFILE)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
        f.write("\n")
    print(f"  [ok] Installed '{SCHEME_NAME}' scheme + '{PROFILE['name']}' profile in {path}")


def main() -> int:
    paths = find_wt_settings()
    if not paths:
        print("  [skip] Windows Terminal settings.json not found")
        return 0
    for path in paths:
        patch_settings(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
