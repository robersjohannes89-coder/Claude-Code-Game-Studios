<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Einsatz Nachtriegel

Taktischer Ego-Shooter für Android, gebaut in Godot 4.7.2 (Mobile-Renderer, Vulkan).

**Hypothese:** Spähen, leise öffnen oder rammen, rufen statt schießen: Trägt das auf dem Handy mit Touch-Steuerung einen ganzen Einsatz?

**Status:** in Arbeit, Version 0.4 mit fünf festen Einsätzen, Zufallseinsätzen, wählbarer Ausrüstung, Kollegen und Taser. Version 0.2 lief auf dem Handy des Auftraggebers relativ flüssig, 0.4 ist auf einem Gerät noch nicht getestet.

## Starten
- Am PC: `godot --path .` (WASD, Maus, E öffnen/halten, V spähen, B rammen, F rufen, G Blendgranate, R laden, Q Waffe, T Licht, C ducken, Umschalt rennen, 4 Taser, H Team halten/folgen, J Team in den Raum schicken, X Einsatz beenden)
- APK: `godot --headless --path . --export-release Android build/einsatz-nachtriegel.apk`. Der Signaturschlüssel kommt über `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER` und `_PASSWORD` und gehört nicht ins Repo. Updates brauchen denselben Schlüssel.

## Aufbau
- `data/tuning.json`: alle Spielwerte. `data/missions/*.json`: feste Aufträge (Schauplatz, Gegner, Geiseln, Ziele, Startpunkt). `data/maps.json`: Plätze, aus denen `scripts/missions.gd` Zufallseinsätze mischt. `data/weapons.json`: Waffen und Anbauteile. `data/voices.json`: alle Sprechzeilen.
- `scripts/`: `main` Menüs, `game` Einsatzlogik, `player`, `loadout` Ausrüstung, `enemy`, `mate` ein Kollege, `team` Führung der Kollegen, `door`, `hud`, `sfx`, `person` Figuren, `assets` Material und Licht.
- `tools/`: erzeugt die Schauplätze samt vorberechnetem Licht (`LEVEL=villa|lager python3 tools/villa.py assets`, Räume und Möbel in `tools/levels/`), Texturen, Modelle, Figuren, Töne und Stimmen (`tools/voices.py`).
- `dev/bot.gd`: automatische Durchläufe, `-- --bot=<datei.json>`.

## Erkenntnisse
Rückmeldung zu 0.2: läuft relativ flüssig; Gegner stürmten nach einem Schuss alle auf den Spieler. In 0.3 halten sie Deckung und lassen sich bedrohen.

Rückmeldung zu 0.3: mehr Abwechslung bei den Gegnern, kleinerer Feuerknopf rechts, Kollegen, Taser. In 0.4 umgesetzt: neun Gegnertypen mit eigenem Temperament und sieben Aussehen, die bei jedem Start neu gemischt werden; bis zu drei Kollegen, die folgen, sich an Türen aufstellen, Räume sichern, anrufen und fesseln und nur auf Kämpfende schießen.

Falle in GDScript: Nach `if a: x; if b: y` in einer Zeile gehört ein folgendes `else` zum inneren `if`.
