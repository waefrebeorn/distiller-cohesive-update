#!/usr/bin/env python3
"""
eink_menu_registry.py — cohesive-update step 2: registry-driven
menu for the v1 e-ink.

The original main.py hardcodes its menu apps. This module makes
the menu read the SHARED apps.json (from the cohesive update) so
the v1 shows its 8 beta apps AND any new registry entries, in
one scrolling menu. The original main.py is preserved untouched
in the archive; this is the cohesive boot layer on top.

Usage (on the v1, after sync):
    cp examples/main.py examples/main.py.orig
    python3 eink_menu_registry.py   # prints the patched main.py
"""
import json
import os
import sys
import textwrap

REGISTRY = "/home/distiller/cohesive-update/apps.json"
SDK_EXAMPLES = "/home/distiller/DistillerSDK/examples"
# local copy used when generating off-device
LOCAL_REGISTRY = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "apps.json")

def load_registry(path=None):
    if path is None:
        # prefer the on-device path, fall back to the local copy
        path = REGISTRY if os.path.exists(REGISTRY) else LOCAL_REGISTRY
    with open(path) as f:
        return json.load(f)

def app_file_exists(app):
    """Map a registry entry to its local app file (if any)."""
    local = app.get("local")
    if not local:
        return None
    p = os.path.join(SDK_EXAMPLES, local)
    return p if os.path.exists(p) else None

def generate_patched_main():
    """Generate the registry-driven HomePageUI component block."""
    reg = load_registry()
    local_apps = [a for a in reg["apps"] if app_file_exists(a)]
    remote_apps = [a for a in reg["apps"] if a.get("web")]

    lines = []
    lines.append("# --- cohesive-update: registry-driven menu ---")
    lines.append(f"REGISTRY = {json.dumps(REGISTRY)}")
    lines.append("")
    lines.append("def _registry_apps():")
    lines.append("    import json as _json")
    lines.append("    try:")
    lines.append("        with open(REGISTRY) as _f:")
    lines.append("            _r = _json.load(_f)")
    lines.append("        return [a for a in _r['apps'] if a.get('local')]")
    lines.append("    except Exception:")
    lines.append("        return []")
    lines.append("")
    lines.append("def build_registry_menu(gui, size, line_thickness):")
    lines.append("    from pkg_resources import resource_filename")
    lines.append("    import os as _os")
    lines.append("    from distiller.gui.components import TextBox")
    lines.append("    for app in _registry_apps():")
    lines.append("        icon = None")
    lines.append("        # map category to an icon if we have one")
    lines.append("        cat_icon = {")
    lines.append("            'system': 'wifi.png', 'ai': 'paint.png',")
    lines.append("            'read': 'book.bmp', 'camera': 'camera.png',")
    lines.append("            'media': 'images.png', 'game': 'game.png',")
    lines.append("        }.get(app.get('category'))")
    lines.append("        if cat_icon:")
    lines.append("            cand = resource_filename('distiller', _os.path.join(")
    lines.append("                'resources', 'icons', cat_icon))")
    lines.append("            if _os.path.exists(cand):")
    lines.append("                icon = cand")
    lines.append("        gui.add_component(TextBox(")
    lines.append("            text=app['name'].lower(), size=size,")
    lines.append("            font_size=20, line_thickness=line_thickness,")
    lines.append("            corner_radius=5, icon_path=icon))")
    lines.append("")

    # the click() patch: launch by registry id -> filename
    lines.append("def registry_click(app_name):")
    lines.append("    import subprocess as _sp")
    lines.append("    from pathlib import Path")
    lines.append("    for app in _registry_apps():")
    lines.append("        if app_name in app['name'].lower():")
    lines.append("            local = app.get('local')")
    lines.append("            if local:")
    lines.append("                p = Path('/home/distiller/DistillerSDK/examples') / local")
    lines.append("                if p.exists():")
    lines.append("                    _sp.Popen(['venv/bin/python', str(p)]).wait()")
    lines.append("            return True")
    lines.append("    return False")
    lines.append("")

    return "\n".join(lines)

def main():
    patched = generate_patched_main()
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/main_registry_patch.py"
    with open(out, "w") as f:
        f.write(patched)
    print(f"wrote {out} ({len(patched)} bytes)")
    print()
    print("Apply on the v1:")
    print("  # back up the original (already in the archive)")
    print("  cp ~/DistillerSDK/examples/main.py ~/DistillerSDK/examples/main.py.orig")
    print("  # add the registry functions + replace the hardcoded block")
    print(f"  cat {out} >> ~/DistillerSDK/examples/main.py")
    print()
    print("Registry apps found:", len(load_registry()["apps"]))

if __name__ == "__main__":
    main()
