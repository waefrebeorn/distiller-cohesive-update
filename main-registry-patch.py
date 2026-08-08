# --- cohesive-update: registry-driven menu ---
REGISTRY = "/home/distiller/cohesive-update/apps.json"

def _registry_apps():
    import json as _json
    try:
        with open(REGISTRY) as _f:
            _r = _json.load(_f)
        return [a for a in _r['apps'] if a.get('local')]
    except Exception:
        return []

def build_registry_menu(gui, size, line_thickness):
    from pkg_resources import resource_filename
    import os as _os
    from distiller.gui.components import TextBox
    for app in _registry_apps():
        icon = None
        # map category to an icon if we have one
        cat_icon = {
            'system': 'wifi.png', 'ai': 'paint.png',
            'read': 'book.bmp', 'camera': 'camera.png',
            'media': 'images.png', 'game': 'game.png',
        }.get(app.get('category'))
        if cat_icon:
            cand = resource_filename('distiller', _os.path.join(
                'resources', 'icons', cat_icon))
            if _os.path.exists(cand):
                icon = cand
        gui.add_component(TextBox(
            text=app['name'].lower(), size=size,
            font_size=20, line_thickness=line_thickness,
            corner_radius=5, icon_path=icon))

def registry_click(app_name):
    import subprocess as _sp
    from pathlib import Path
    for app in _registry_apps():
        if app_name in app['name'].lower():
            local = app.get('local')
            if local:
                p = Path('/home/distiller/DistillerSDK/examples') / local
                if p.exists():
                    _sp.Popen(['venv/bin/python', str(p)]).wait()
            return True
    return False
