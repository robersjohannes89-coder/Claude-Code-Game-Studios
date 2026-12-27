<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Einsatz Nachtriegel

Taktischer Ego-Shooter für Android, gebaut in Godot 4.7.2 (Mobile-Renderer, Vulkan).

**Hypothese:** Spähen, leise öffnen oder rammen, rufen statt schießen: Trägt das auf dem Handy mit Touch-Steuerung einen ganzen Einsatz?

**Status:** in Arbeit, Version 0.2 mit fünf festen Einsätzen und Zufallseinsätzen. Auf einem echten Gerät noch nicht getestet.

## Starten
- Am PC: `godot --path .` (WASD, Maus, E öffnen/halten, V spähen, B rammen, F rufen, G Blendgranate, R laden, Q Waffe, T Licht, C ducken, Umschalt rennen)
- APK: `godot --headless --path . --export-release Android build/einsatz-nachtriegel.apk`. Der Signaturschlüssel kommt über `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER` und `_PASSWORD` und gehört nicht ins Repo. Updates brauchen denselben Schlüssel.

## Aufbau
- `data/tuning.json`: alle Spielwerte. `data/missions/*.json`: feste Aufträge (Schauplatz, Gegner, Geiseln, Ziele, Startpunkt). `data/maps.json`: Plätze, aus denen `scripts/missions.gd` Zufallseinsätze mischt. `data/voices.json`: alle Sprechzeilen.
- `scripts/`: `main` Menüs, `game` Einsatzlogik, `player`, `enemy`, `door`, `hud`, `sfx`, `person` Figuren, `assets` Material und Licht.
- `tools/`: erzeugt die Schauplätze samt vorberechnetem Licht (`LEVEL=villa|lager python3 tools/villa.py assets`, Räume und Möbel in `tools/levels/`), Texturen, Modelle, Figuren, Töne und Stimmen (`tools/voices.py`).
- `dev/bot.gd`: automatische Durchläufe, `-- --bot=<datei.json>`.

## Erkenntnisse
Noch keine: wartet auf den ersten Test durch den Auftraggeber.
