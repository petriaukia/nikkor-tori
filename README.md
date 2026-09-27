# Nikon-objektiivien demokuvat

Staattinen sivu Tori-ilmoituksen liitteeksi: kuusi objektiivia, D7000-runko, alkuperäiset JPEG-tiedostot ladattavissa.

## Rakenne

```text
testikuvat/        kameran alkuperäiset (JPG + NEF), ei repossa
photos/<objektiivi>/<rooli>/   julkaistavat JPEG-kopiot
luokitus.json      objektiivien nimet ja kuvaukset, kuvien roolit
site/              sivupohja, tyylit, katselin
tools/             lajittelu, laatutarkistus, rakennus, linkkitarkistus
_site/             rakennettu sivusto, ei repossa
```

Roolit: `maisema`, `paperitesti`, `klaffi` (näkyy vain pienenä linkkinä), `muu` ja `hylatty` (eivät näy sivulla eivätkä mene repoon).

## Asennus

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

## Kuvien lisääminen

1. Kopioi kameran tiedostot kansioon `testikuvat/`.
2. Merkitse klaffi-, paperitesti-, muu- ja hylätyt kuvat `luokitus.json`-tiedoston kohtaan `roolit`. Listaamaton kuva on maisemakuva.
3. Lajittele: `.venv/bin/python tools/lajittele.py` (kokeile ensin `--dry-run`).

Objektiivi tunnistetaan Nikonin maker note -tiedosta (polttovälialue ja suurin aukko). Uusi objektiivi lisätään `luokitus.json`-tiedoston kohtaan `objektiivit`; `exif_lens`-arvot näkyvät lajittelun virheilmoituksessa. Sirullisen objektiivin puuttuvat tiedot voi antaa kohdassa `kasin` (ks. Samyang).

## Laatutarkistus

```bash
.venv/bin/python tools/laatu.py
```

Raportoi puhki palaneiden pikseleiden osuuden ja terävyyden (Laplacen varianssi) verrattuna saman kansion muihin kuviin. Ei poista mitään. Vaalea taivas näkyy ylivalotuksena, joten katso merkityt kuvat itse.

## Paikallinen esikatselu

```bash
.venv/bin/python tools/rakenna.py && .venv/bin/python tools/tarkista.py
python3 -m http.server 8790 --directory _site
```

Kaikki osoitteet ovat suhteellisia, joten sivu toimii myös GitHub Pagesin projektipolun alla (`https://<käyttäjä>.github.io/<repo>/`).

## Julkaisu

1. Luo GitHub-repo ja pushaa `main`. Ilmaisella tilillä Pages vaatii julkisen repon.
2. Repon asetuksista: Settings → Pages → Source: GitHub Actions.
3. `.github/workflows/pages.yml` rakentaa ja julkaisee sivun jokaisesta pushista.
