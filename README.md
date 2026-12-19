# GeoCarbon Sans

A variable sans serif for web and desktop. Version 1.000 includes seven weights from Light to Black, matching italics and two variable fonts with a continuous weight range from 300 to 900.

[geocarbon.vinz3210.gg](https://geocarbon.vinz3210.gg/) · [Font package](GeoCarbon-Sans-1.000.zip) · [Desktop](geocarbon-site/download/GeoCarbon-Sans-1.000-Desktop.zip) · [Web](geocarbon-site/download/GeoCarbon-Sans-1.000-Web.zip)

## Preview

![GeoCarbon Sans type specimen](GeoCarbon-Sans-1.000/specimen.png)

Open [the interactive specimen](geocarbon-site/index.html) locally to try the fonts in English or German. Keep the site folder intact. [Website instructions](geocarbon-site/README.md) and a [complete site archive](GeoCarbon-Sans-Website.zip) are included.

## Build and verify

The [font directory](GeoCarbon-Sans-1.000/) contains the source, static and variable fonts, CSS, specimen and checksums. From that directory, use Python 3.12 to rebuild and test the family.

```sh
python -m pip install fonttools==4.54.0 brotli==1.2.0
python source/build.py
python source/check.py
```

The build downloads the two pinned Rubik sources and verifies their checksums. See the [build notes](GeoCarbon-Sans-1.000/README.md) for offline builds. The website and ZIPs are snapshots. Refresh them after changing the fonts.

## Credits and font license

GeoCarbon Sans is a modification of Rubik 2.300. Copyright 2015 The Rubik Project Authors. See the [SIL Open Font License 1.1](GeoCarbon-Sans-1.000/OFL.txt) for the font software.

GeoGuessr’s typography by Letters from Sweden served as a visual reference. This is an independent project with no affiliation or endorsement from either company.
