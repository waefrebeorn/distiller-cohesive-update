# THE COHESIVE DISTILLER UI — design for unifying both devices

*The developer (PamirAI) told the user they never finished the
graphical interface unification. The v1 e-ink UI and the CM5
"Distiller-Phone" web UI were built as separate worlds. With the
v0.5 beta code archived, this design makes them ONE boot
experience. The original code is safe; this is the cohesive
update.*

## THE RULE (from the user)

**Keep the old graphical UI (the v1 e-ink) exactly as it is —
the human-touch interface. Do NOT redesign it. Give it the
features of the new device's updates (remote control, the
services, the pairing) by working on the CODE only. As an AI we
did not do the human-touch visual work — so we stay in the code,
never in the pixels.**

## THE DEV TEAM'S RULES (tommy1901, Discord 2026-08-07)

1. **"Make sure you don't upgrade Linux — it's gonna f up the
   device."** The v1 stays on its EXACT OS (Debian 12 bookworm,
   kernel 6.6.31+rpt-rpi-v8). NO dist-upgrade, NO kernel change,
   NO apt upgrade of the base system. All new software is layered
   ON TOP: Python packages, model files, MCP servers, kernels
   built in-place — never the OS itself.
2. **"Don't touch the OG one lol."** The original v0.5 beta is
   preserved as-is (archived byte-for-byte + still on the device,
   untouched). New features are ADDITIONS via the registry, never
   modifications to the original apps or boot DNA.
3. **"Docs or repos are not up to date — your best bet is just
   read what's in the device lol."** The DEVICE is the source of
   truth, not the repos. Confirms our approach: we pulled the
   full CM5 code from the device itself (~/cm5-code/), not from
   GitHub. Any fork must be verified against device code, not
   repo code.
4. **"Both devices should be able to upgrade to use our app
   (not guaranteed how long we'll support it tho)."** The v1 CAN
   join the new app ecosystem — the stable-channel path
   (distiller-update 3.3.1) is the supported way; we've verified
   it works on the new device and prepared it for the v1.

Implementation consequence:
- The v1 e-ink menu keeps its exact original look (Canvas, Text,
  TextBox, ScrollGUI, the 8 apps, the fonts, the icons).
- New features arrive as *registry entries and services* — the
  menu reads apps.json and gains entries (remote UI, device
  apps) without changing its rendering.
- No new themes, no new layouts, no visual redesigns. Code only.
- **NO Linux upgrades on the v1. Ever. The OS is frozen.**
- **The OG device is a museum piece with new wings, not a
  renovation.**

---

## The two interfaces (the gap)

### v1 — Distiller One (e-ink, the original beta)
- **Framework:** Python SDK GUI (`distiller/gui/`)
  - `Canvas` — drawable area (240×416), checkpoint/flush
  - `GUIComponent` — base class (position)
  - `Text`, `Icon`, `Box`, `TextBox` — components
  - `GUI`, `ScrollGUI` — containers (menu scrolling)
  - `Page`, `Application` — app lifecycle
  - `Eink` peripheral + SAM GPIO buttons (3 buttons: up/down/select)
- **The menu apps (8):** WIFI_SETTING, TINY_DIFFUSION, EBOOK_HID,
  CAMERA_PRINT, GALLERY, GAME_ENGINE, SOUL, TRANSCRIPTION
- **Boot:** rc.local → alsactl restore → `DistillerSDK/boot_up.sh`
  (fan daemon + `examples/main.py` = the menu)
- **Character:** local, offline, physical (e-ink, buttons, camera)

### v2 — CM5 "Distiller-Phone" (the new device)
- **Framework:** Node monorepo (`/usr/lib/claude-code-web-manager`)
  - `apps/main` — Express server (views, routes, services, proxy)
  - `apps/happy-backend` — auth, sessions, DB
  - `apps/happy-client` — compiled web UI (`dist/index.html`,
    title "Distiller-Phone")
  - `packages/` — database, security, shared-types
- **Views:** happy-login, happy-change-password, install-mobile,
  install-unix/windows (device pairing!)
- **Services:** code-server, diagnostics, dynamic-proxy,
  port-config, port-discovery (WebRTC/relay)
- **Character:** remote, cloud-connected, web-based (browser UI)

### The disconnect
The v1's soul (the 8 e-ink apps — tiny diffusion, ebook, camera
paint, gallery, soul) does NOT appear in the v2 UI. The v2's
power (remote control, auth, pairing, proxies) does NOT reach the
v1. Two halves of one device that never met.

---

## THE COHESIVE UPDATE — one boot, both worlds

### Principle
**The v1 e-ink stays the local face; the v2 web UI becomes the
remote face; ONE shared app registry drives both.**

### Architecture

```
                    +----------------------------+
                    |   APP REGISTRY (shared)    |
                    |  apps.json: id, name,      |
                    |  local(handler), web(url), |
                    |  icon, category            |
                    +------------+---------------+
                                 |
              +------------------+------------------+
              |                                     |
    +---------v---------+                 +----------v---------+
    | v1 E-INK MENU     |                 | v2 WEB UI          |
    | (Python, local)   |                 | (Node, remote)     |
    | renders registry  |                 | renders registry   |
    | 8 apps + new      |                 | 8 apps + services  |
    +---------+---------+                 +----------+---------+
              |                                     |
              |  sync: scp/apps.json over ssh       |
              +-------------------------------------+
```

### The 5 build steps

**1. The shared app registry (`apps.json`)**
One JSON that lists every app in both worlds:
```json
{
  "schema": "distiller-app-registry-v1",
  "apps": [
    {"id": "wifi", "name": "WIFI_SETTING", "local": "app_wifi_setting.py",
     "web": null, "category": "system"},
    {"id": "diffusion", "name": "TINY_DIFFUSION",
     "local": "app_tiny_diffusion.py", "web": null, "category": "ai"},
    {"id": "ebook", "name": "EBOOK_HID", "local": "app_ebook_kid.py",
     "web": null, "category": "read"},
    {"id": "camera", "name": "CAMERA_PRINT",
     "local": "app_camera_paint.py", "web": null, "category": "camera"},
    {"id": "gallery", "name": "GALLERY", "local": "app_gallery.py",
     "web": null, "category": "media"},
    {"id": "soul", "name": "SOUL", "local": "app_soul.py",
     "web": null, "category": "ai"},
    {"id": "webui", "name": "DISTILLER-PHONE", "local": null,
     "web": "http://192.168.1.70:3000", "category": "remote"}
  ]
}
```
Both UIs read this file — the e-ink menu renders local apps,
the web UI renders web apps, and each shows the other's existence.

**2. The e-ink menu reads the registry**
Patch `examples/main.py` to load `apps.json` instead of the
hardcoded list. The 8 original apps stay; new entries appear
automatically. (Preserves the beta's exact app list while making
it extensible — the user's "the software is the artifact" rule.)

**3. The web UI adds a "DEVICE APPS" section**
The happy-client web UI gets a registry view listing the e-ink
apps (read-only, with a "running on the e-ink now" status). This
is the bridge: from your phone you SEE what's on the physical
screen.

**4. The bridge service (both directions)**
A small sync daemon (on the v1 or a shared host) that:
- pushes `apps.json` to both devices
- polls the v1's current app (from main.py state) → shows on web
- lets the web UI trigger a local app launch (ssh → python)

**5. Cohesive boot**
The v1 boots to its e-ink menu (original rc.local DNA preserved);
the CM5 boots to its web UI; both read the same registry; the
pairing views on v2 (install-mobile, install-unix/windows) become
the documented way to reach the v1 from anywhere.

---

## What this preserves vs what it adds

| Preserved (the artifact)          | Added (the cohesion)          |
|-----------------------------------|-------------------------------|
| v0.5 SDK untouched in archive     | shared apps.json registry     |
| 8 original e-ink apps             | web UI shows e-ink apps        |
| rc.local boot DNA                 | e-ink menu reads registry      |
| Canvas/Text/Icon framework        | remote launch bridge           |
| v2 auth/pairing/proxy stack       | one boot, two faces            |

---

## File map

```
~/distiller_docs/cohesive-update/
  apps.json                 <- the shared registry (build step 1)
  eink-menu-patch.py        <- main.py loader patch (step 2)
  webui-deviceapps.patch    <- happy-client addition (step 3)
  bridge-sync.sh            <- sync daemon (step 4)
  README.md                 <- this plan
```

The archive (v1-archive/, 6.9GB) is the safety net. The cohesive
update is the next chapter — and it starts from the exact bytes
the developer shipped, not a rewrite.
