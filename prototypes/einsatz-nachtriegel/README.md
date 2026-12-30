<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Einsatz Nachtriegel

Taktischer Ego-Shooter für Android, gebaut in Godot 4.7.2 (Mobile-Renderer, Vulkan).

**Hypothese:** Spähen, leise öffnen oder rammen, rufen statt schießen: Trägt das auf dem Handy mit Touch-Steuerung einen ganzen Einsatz?

**Status:** in Arbeit, Version 0.12 mit zehn festen Zugriffen, einer offenen Welt, vier Scharfschützeneinsätzen, Zufallseinsätzen, sieben Großeinsätzen in mehreren Schritten, wählbarer Ausrüstung, Kollegen und Taser. Version 0.2 lief auf dem Handy des Auftraggebers relativ flüssig, 0.12 ist auf einem Gerät noch nicht getestet.

## Starten
- Am PC: `godot --path .` (WASD, Maus, E öffnen/halten, V spähen, B rammen, F rufen, G Blendgranate, R laden, Q Waffe, T Licht, C ducken, Z hinlegen, Umschalt halten zum Rennen oder im Fernrohr Luft anhalten, 4 Taser, H Teammenü und dann 1 bis 9, J Team in den Raum schicken, X Einsatz beenden)
- APK: `godot --headless --path . --export-release Android build/einsatz-nachtriegel.apk`. Der Signaturschlüssel kommt über `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER` und `_PASSWORD` und gehört nicht ins Repo. Updates brauchen denselben Schlüssel.

## Aufbau
- `data/tuning.json`: alle Spielwerte. `data/missions/*.json`: feste Aufträge (Schauplatz, Gegner, Geiseln, Ziele, Startpunkt). `data/ops.json`: mehrstufige Aufträge, `tools/places.py` berechnet die Plätze an Wänden und an Regalen. `data/maps.json`: Plätze, aus denen `scripts/missions.gd` Zufallseinsätze mischt. `data/sniper.json`: Scharfschützeneinsätze. `data/viertel.json`: Plätze, Streifen und Häuser der offenen Welt, Stellungen, Wege und Zielpersonen. `data/weapons.json`: Waffen und Anbauteile. `data/voices.json`: alle Sprechzeilen.
- `scripts/`: `main` Menüs, `game` Einsatzlogik, `player`, `loadout` Ausrüstung, `enemy`, `mate` ein Kollege, `team` Führung der Kollegen, `sniper` Sichtbarkeit, Suche und Ziele der Scharfschützeneinsätze, `district` offene Welt, `twist` Zwischenfälle (Verstärkung, Stromausfall), `door`, `hud`, `sfx`, `person` Figuren, `props` Lampen, liegende Waffen und Tränengas, `beams` sichtbare Lichtkegel, `assets` Material und Licht.
- `tools/`: erzeugt die Schauplätze samt vorberechnetem Licht (`LEVEL=villa|lager|hochhaus|flughafen|klinik python3 tools/villa.py assets`, Räume und Möbel in `tools/levels/`; Außenkarten mit `LEVEL=gehoeft|steinbruch python3 tools/field.py assets`; das Viertel mit `LEVEL=viertel python3 tools/stadt.py assets`), Texturen, Modelle, Figuren, Töne und Stimmen (`tools/voices.py`). Hände: `python3 tools/hands.py <MakeHuman-Daten> <Ausgabe>` schreibt `hand_R.glb`, `hand_L.glb` und `hands.npz`, danach `python3 tools/hand_poses.py <Ausgabe>` für die Fingerhaltungen (`hand_poses.json`, `hand_props.json`). Gegner-Waffen als eine Datei: `python3 tools/fuse.py <Modellordner> <Waffe>...` erzeugt `<Waffe>_w.glb`.
- Schüsse, Schalldämpfer und Nachladen stammen aus echten Aufnahmen: The Free Firearm Sound Library, CC0, von Ben Jaszczak, Brian Nelson, Kevin Heras und Matthew Nanney. `tools/shots.py` mischt die Schüsse aus den unbearbeiteten Originalspuren mehrerer Mikrofone (draußen, im Raum, aus der Ferne), `tools/guns.py` schneidet die Handgriffe.
- Licht und Material: vorberechnetes Licht je Schauplatz. `shaders/pbr.gdshaderinc` rechnet dazu GGX-Spiegelungen der Lampen. Der Mobile-Renderer kann keinen volumetrischen Nebel, deshalb summieren `shaders/beam*.gdshader` den Dunst je Lichtkegel in wenigen Schritten auf.
- Tageszeit: jeder Schauplatz ist für Regennacht und Abendsonne vorberechnet (`*_gold*`), wählbar mit dem Knopf „Zeit“ in der Einsatzauswahl. Oberflächen stammen aus Scans (`tools/photo.py`), Schichten wie Schmutz und Abrieb mischt der Shader dazu.
- `dev/bot.gd`: automatische Durchläufe, `-- --bot=<datei.json>`.

## Erkenntnisse
Rückmeldung zu 0.2: läuft relativ flüssig; Gegner stürmten nach einem Schuss alle auf den Spieler. In 0.3 halten sie Deckung und lassen sich bedrohen.

Rückmeldung zu 0.3: mehr Abwechslung bei den Gegnern, kleinerer Feuerknopf rechts, Kollegen, Taser. In 0.4 umgesetzt: neun Gegnertypen mit eigenem Temperament und sieben Aussehen, die bei jedem Start neu gemischt werden; bis zu drei Kollegen, die folgen, sich an Türen aufstellen, Räume sichern, anrufen und fesseln und nur auf Kämpfende schießen.

Neu in 0.5: Auf den Außenkarten zählen Haltung, Licht, Gras und Bewegung für die Sichtbarkeit. Automatische Durchläufe kommen schleichend meist unentdeckt durch, rennend werden sie meist gesehen.

Neu in 0.6: Temperamente von „schießt sofort“ bis „flieht“, Unbewaffnete greifen nach liegenden Waffen, Tränengas, Gasmaske, Nachtsicht, Lampen zum Ausschießen, Hochhaus, Flughafen und Klinik, Teammenü mit acht Befehlen, vier neue Hauptwaffen, Lichtkegel und Bewegungsunschärfe. „P90“ ist ein echter Produktname und sollte vor einer Veröffentlichung ersetzt werden.

Neu in 0.8: ein erfundenes Viertel mit sechs begehbaren Häusern (34 Räume), Straßen und Streifen als offene Welt. Jedes Haus hat einen eigenen Auftrag, die Reihenfolge ist frei. Befreite Häuser bleiben nur frei, wenn man mit dem Einsatzwagen abfährt. Zwei feste Einsätze über je zwei Häuser. In den übrigen Zugriffen können Verstärkung, Stromausfall und als Geisel getarnte Täter dazukommen.

Neu in 0.9: sicherer Start und neue Schüsse. Beim Laden wird der sicherste Zugang gewählt; wer den Start sehen oder dort vorbeilaufen könnte, steht woanders. Kollegen beginnen im selben Raum und warten, bis der Spieler losgeht. Bis dahin bemerkt ihn höchstens 30 Sekunden lang niemand. Prüfen: `dev/bot.gd`, Befehle `safe` und `idle`. Dazu sechs Ersatzmagazine für jede Waffe, ein Maschinengewehr mit Gurtkasten (100 oder 200 Schuss), der Befehl "Ziel ausschalten", Kollegen, die der Schusslinie ausweichen, und Scharfschützeneinsätze, in denen Wachen lautlos fallen dürfen: Alarm gibt es erst, wenn jemand einen Toten findet und neun Sekunden später noch steht.

0.9.1: Regen ist nur noch zu hören, wo es regnet. Hochhaus, Flughafen und Klinik sind nachts trocken.

Neu in 0.10: Scharfschützeneinsätze auf 310 bis 450 m über ein Tal hinweg. Geschosse fliegen wirklich (Fallhöhe, Luftwiderstand, Seitenwind, Flugzeit, `scripts/ballistic.gd`), der Wind frischt in Böen auf und ist am Ziel anders als beim Schützen, Fahnen zeigen ihn an. Fernrohr mit stufenweiser Vergrößerung bis 25-fach, Strichplatte in mil, Höhenturm und Entfernungsmesser; der Ballistikrechner ist abschaltbar. Zwei nahe Fehlschüsse lösen Alarm aus.

Neu in 0.11: Alle Waffen sind neu in Einzelteile modelliert: Verschluss, Spannhebel, Abzug, Hahn, Schlitten, Lauf, Magazin, Patronen, Deckel und Gurt bewegen sich (`scripts/gun_rig.gd`, Daten in `data/gun_parts.json`). Waffen sind größer im Bild, mit neuen Visieren; beim Zielen füllt das Holovisier etwa ein Drittel der Bildhöhe. Neue Hände mit beweglichen Fingern (`scripts/fp_hand.gd`, Grundlage MakeHuman, CC0). Nachladen je Waffentyp: leer (Magazin fällt, neues, Verschluss vor) oder mit Restmunition (altes Magazin wird behalten, schneller, eine Patrone bleibt im Lauf); Schrotflinte Patrone für Patrone; MG mit Deckel, Kasten und Gurt; Repetierer von Hand. Hülsen und leere Magazine fallen und bleiben liegen, auch bei Gegnern und Kollegen (`scripts/brass.gd`). Gegner tragen einteilige Fassungen (`tools/fuse.py` erzeugt `*_w.glb`).

Neu in 0.12: Großeinsätze mit vier bis fünf Schritten, die aufeinander aufbauen (`scripts/op.gd`, Daten in `data/ops.json`): Schlüsselkarte finden, Strom oder Störsender abschalten, Stahltüren öffnen oder sprengen, Daten übertragen, Stellung halten, Zielperson fassen, Zeugen hinausbringen, Bomben mit Code entschärfen. Lärm hat Folgen: Verstärkung rückt an, das Licht fällt aus. Dazu ein zufälliger Großeinsatz. Zwei neue Schauplätze: U-Bahnhof und Gefängnis. Sechs neue Waffen: Revolver .357, Maschinenpistole .45, Ostgewehr, automatische Flinte, Granatwerfer für Blend- und Gasgranaten, schweres Scharfschützengewehr .50. Schüsse und Funksprüche dazu wurden nicht nach Gehör beurteilt; r357, Werfer und .50 sind aus Aufnahmen anderer Waffen gemischt.

Neu in 0.7: gescannte Oberflächen mit Materialschichten, Abendsonne, feinere Modelle, Five-seveN, P99 und WA 2000 nach Fotos modelliert, Befehl „Leise bleiben“. Kollegen melden Gefallene und sichern Waffen und Geiseln von selbst. Gerannt wird nur mit gehaltener Sprinttaste, nur dann verwischt das Bild. In 0.6 wurden Kollegen mit dem Sichern von Waffen nie fertig, weil ihr Zeitzähler laufend zurückgesetzt wurde. Auch „Five-seveN“, „P99“ und „WA 2000“ sind echte Produktnamen und sollten vor einer Veröffentlichung ersetzt werden.

Falle in GDScript: Nach `if a: x; if b: y` in einer Zeile gehört ein folgendes `else` zum inneren `if`.
