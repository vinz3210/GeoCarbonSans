# GeoCarbon Sans 1.000

GeoCarbon Sans ist eine schmale, leicht gerundete Schriftfamilie. Öffne **specimen.html** lokal für einen editierbaren Satz, die stufenlose Gewichtsachse und einen Kursivschalter. **specimen.png** zeigt das Muster als Bild.

## Erste öffentliche Version

Version 1.000 umfasst sieben Strichstärken mit passenden Kursiven, zwei variable Schriften und 14 statische Schnitte in TTF und WOFF2. Die Website zeigt die Kurzform 1.0.

Falls bereits eine interne Vorschau von GeoCarbon Sans installiert ist, entferne diese vor der Installation. Die Familien- und PostScript-Namen sind gleich geblieben. Aktualisiere beim Selbsthosten die Versionsparameter der Webfonts, um alte Einträge im Browsercache zu vermeiden.

## Konstruktionsdaten im Gesamtpaket

Die zusätzlichen Zeichnungen sind in **source/optical.py** enthalten. **source/settings.json** enthält die Werte der optischen Korrekturen pro Zeichen. Die Schlüssel 0 bis 4 stehen in dieser Reihenfolge für 400, 700, 700 kursiv, 900 und 900 kursiv. Die Liste der Stellgrößen folgt der Reihenfolge in **axes**. Sie betreffen Position, Proportion, Strichstärke, Neigung, Querstriche und Bogenformen. Fehlende Werte entsprechen null. Zwischenstufen entstehen durch Interpolation. Die beiden Dateien beim Neubau neben **source/build.py** belassen.

**source/refine.py** enthält die Korrekturen der Bögen und Balken. **source/refinements.json** enthält die anschließenden Anpassungen an den eigenen Zeichnungen für die fünf Hauptschnitte. Jeder Eintrag gibt die Richtung (0 horizontal, 1 vertikal), die gemeinsam verschobenen Punktindizes und die Verschiebung in Geviert-Einheiten an. Für die Zwischengewichte werden die Werte interpoliert. Die Kursivfassung übernimmt vertikale Verschiebungen entlang der Schriftneigung. Beide Dateien gehören zum Build.

**source/rounds.py** und **source/rounds.json** ergänzen die Geometrie in allen Gewichten mit identischer Punktfolge.

**source/polish.py** und **source/polish.json** bilden den letzten Schritt im Build. Die Parameter beziehen sich auf die Koordinaten der eigenen Zeichnungen vor Einfügen der neuen Rundungen. Die Kurven werden in allen Gewichten und Stilen mit gleicher Punktfolge aufgebaut. Die Reihenfolge der Werte folgt dem oben beschriebenen Schema von **refinements.json**. Fehlende Werte lassen die entsprechenden Koordinaten unverändert. **ALIGNMENT** verschiebt im 700er Master nach der Rundung einzelne Punktgruppen um bis zu zwei Einheiten. Die Verschiebungen fließen in die Interpolation zu den benachbarten Gewichten ein.

**source/kerning.py** erweitert das vorhandene OpenType-Kerning um optische Korrekturen für 3.411 Zeichenpaare. **source/kerning.json** enthält pro Paar 14 Werte in Tausendstel Geviert, zuerst aufrecht von 300 bis 900, dann kursiv in derselben Reihenfolge. Positive Werte vergrößern den Abstand. Die Korrekturen werden zwischen den Gewichten interpoliert und gelten auch für die alternativen Euro- und Yen-Zeichen.

## Desktop

- **variable/ttf/** enthält GeoCarbon Sans VF für Programme mit variablen Schriften. Beide Dateien installieren. Die Gewichtsachse wght reicht durchgehend von 300 bis 900, Standard 400. Aufrecht und kursiv sind getrennte Dateien.
- **static/ttf/** enthält GeoCarbon Sans in 14 Schnitten. Light 300, Regular 400, Medium 500, SemiBold 600, Bold 700, ExtraBold 800 und Black 900 liegen jeweils aufrecht und kursiv vor.
- Für ein Projekt eine der beiden Familien verwenden. Der Zusatz VF und getrennte PostScript-Namen unterscheiden sie. Ältere Programme können zusätzliche Gewichte im Familienmenü einsortieren.

## Web

Für die variable Familie **variable.css** und **variable/woff2/** mit unveränderter Ordnerstruktur ablegen. OFL.txt beilegen.

```html
<link rel="stylesheet" href="./variable.css">
<style>
  body { font-family: 'GeoCarbon Sans VF', system-ui, sans-serif; font-weight: 450; }
  h1 { font-weight: 900; font-style: italic; line-height: 1.1; }
</style>
```

Alternativ **static.css** mit **static/woff2/** und dem CSS-Namen **GeoCarbon Sans** verwenden. Bei statischer Nutzung nur die benötigten @font-face-Regeln verlinken. Die WOFF2-Dateien entsprechen dem Zeichenumfang der TTFs.

## Herkunft und Lizenz

Copyright 2015 The Rubik Project Authors (https://github.com/googlefonts/rubik)

Die Schrift ist eine eigenständig benannte Bearbeitung von Rubik 2.300. Aufrechte und kursive Ausgangsdatei stammen aus [Google Fonts, Revision e09ebe46](https://github.com/google/fonts/tree/e09ebe46ba39be6077deb3fe9a866fce278bb9f8/ofl/rubik). Beide Quelldateien und die vollständige Lizenz sind dort im selben Ordner verfügbar. Der Build prüft die SHA-256-Werte beider Eingaben.

Die Schriftfamilie wird unter der **SIL Open Font License 1.1** weitergegeben. Der vollständige Originaltext mit Copyright steht in [OFL.txt](OFL.txt). Bei Weitergabe der Fonts diese Hinweise und die Lizenz beibehalten. Die Lizenz gilt für die Schriftsoftware. Den Namen vor einem öffentlichen Markenauftritt gesondert prüfen.

## Gestaltung und Umfang

- Das Design verwendet ein Geviert von 1000 Einheiten, 746 Einheiten Versalhöhe und eine mit der Stärke ansteigende x-Höhe. Die Kursivfassung basiert auf der kursiven Quelle und eigenen Konstruktionen mit rund 6,84 Grad Neigung. Die Gewichtsachse ist um Regular zentriert.
- 893 Unicode-Zuordnungen pro Datei. Enthalten sind unter anderem ÄÖÜäöüßẞ, € und europäische Akzente. Aus der Quelle übernommene weitere Schriftsysteme wurden nicht sprachlich abgenommen. Für nicht enthaltene Zeichen eine Ersatzschrift angeben.
- Geprüft mit FontTools, Chromium und Windows über temporäres Laden im Arbeitsspeicher. Stichproben zu Kerning, Umlauten und Zwischengewichten. Keine vollständige Prüfung aller Sprachkombinationen oder sämtlicher Desktopprogramme.

## Nachbauen

Getestet mit Python 3.12, FontTools 4.54.0 und Brotli 1.2.0. Aus dem entpackten Ordner ausführen. Der Build schreibt die Fontdateien neu und benötigt für den automatischen Bezug der Quellen Internetzugang.

```sh
python -m pip install fonttools==4.54.0 brotli==1.2.0
python source/build.py
python source/check.py
```

Offline zwei verifizierte Eingabedateien in der Reihenfolge aufrecht, kursiv übergeben.

```sh
python source/build.py "Rubik[wght].ttf" "Rubik-Italic[wght].ttf"
```

Die CSS- und Musterdateien sind eigenständige Vorlagen. **SHA256SUMS.txt** listet die Prüfsummen der gelieferten Dateien.
