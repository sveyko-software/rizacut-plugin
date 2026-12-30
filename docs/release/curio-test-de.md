# RizaCut auf der Curio testen

Vielen Dank fürs Testen! Diese Version ist experimentell: Wir haben selbst keine
Curio und konnten sie nur ohne Plotter prüfen. Bitte bleib beim Plotter. **Wenn
der Kopf irgendwo anstößt oder in die falsche Richtung fährt, schalte die Curio
sofort aus.** Mach mit dem nächsten Schritt erst weiter, wenn der vorige klappt.

RizaCut benutzt nur den **linken** Werkzeughalter. Der rechte bleibt leer.

## Vorbereitung

1. Silhouette Studio schließen.
2. RizaCut installieren und Inkscape neu starten. Die Installer sind noch nicht
   signiert, Windows kann deshalb warnen.
3. In Inkscape **RizaCut > Send to Cutter** öffnen (im Menü für Erweiterungen).
4. Auf der Registerkarte **Cutter** bei **Mat (Curio only)** deine Matte wählen.

## 1. Verbindung (ohne Zeichnen)

**Cutter > Show cutter info > Apply.** Erwartet: Modell „Silhouette Curio“,
eine Firmware-Version und ein Status.

## 2. Kleines Quadrat mit dem Stift

1. Stift links einsetzen, Papier auf die Matte legen, Matte laden.
2. Eine Seite in Größe der Matte anlegen und ein Quadrat von 20 mm zeichnen,
   10 mm von der linken oberen Ecke entfernt. Es braucht eine Kontur.
3. **Cut:** Material **Pen (draw)**. **Advanced:** „Use these settings instead of
   the material preset“ anhaken, Force 5, Speed 5.
4. **Apply**, Vorschau prüfen, starten.

Bitte prüfen: Ist das Quadrat 20 x 20 mm groß? Liegt es an der richtigen Stelle
und ist es nicht gespiegelt? Fährt der Kopf am Ende sauber zurück?

## 3. Große Zeichnung mit dem Stift

Ein Rechteck nahe am Rand der Matte, danach deine Datei mit dem Hershey-Text.

## 4. Messer auf Kopierpapier

1. Messer links einsetzen und auf 5 drehen.
2. **Advanced:** den Haken wieder entfernen. **Cut:** Material **Copy paper**.
3. **Cutter > Test cut > Apply.** Es entstehen 5 kleine Quadrate mit steigender
   Kraft (2, 4, 6, 8, 10). Welches ist das schwächste, das sauber durchgeschnitten ist?

## 5. Feine Details

Dasselbe kleine, feine Motiv einmal mit RizaCut und einmal mit Silhouette Studio
schneiden. Ein Foto von beiden nebeneinander hilft sehr.

## Rückmeldung

Bitte schick mir, bis zu welchem Schritt es geklappt hat, und die Log-Datei. Ihren
Ort zeigt RizaCut nach jedem Auftrag an, meist `%TEMP%\rizacut-log.txt`. Sie
enthält die gesendeten Befehle (also auch die Koordinaten der Zeichnung), die
Antworten des Plotters und deine Windows-Version. RizaCut selbst verschickt nichts.
