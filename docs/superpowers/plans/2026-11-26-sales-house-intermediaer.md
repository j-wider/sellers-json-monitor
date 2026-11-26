# Sales House und Intermediär: Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Den Verkaufsweg „Vermarkter“ je Website in „exklusives Sales House“ und „Intermediär“ aufteilen und „Reseller“ im Dashboard abschaffen.

**Architecture:** `sales_path` liefert weiter den Rohweg. Eine neue Funktion in `scripts/vermarkter.py` bestimmt je Website das Sales House. `build_adstxt` rechnet in zwei Durchgängen: erst Rohwege und Kandidaten, dann die endgültigen Wege. Das Dashboard liest nur neue Schlüssel und Felder.

**Tech Stack:** Python 3 (nur Standardbibliothek, unittest), D3 im Browser.

**Spec:** `docs/superpowers/specs/2026-11-26-sales-house-intermediaer-design.md` (ergänzt `2026-11-13-adstxt-vermarkter-design.md`)

## Global Constraints

- Schwellen: `MIN_SSPS = 3`, `FACTOR = 2`.
- Wegschlüssel und Reihenfolge: `["selbst", "sales_house", "intermediaer", "google", "unbekannt"]`.
- Bezeichnungen: „selbst verkauft“, „über exklusives Sales House“, „über Intermediär“, „über Google-Bidding“, „unbekannte Seller-ID“.
- Das Wort „Reseller“ erscheint im Dashboard nicht mehr, `RESELLER` nur als wörtlicher ads.txt-Eintrag.
- Vertrauliche Konten (`owner_key == "vertraulich"`) sind nie Sales House.
- Keine neue handgepflegte Liste.

## Review Focus

- MANAGERDOMAIN mit `www.` oder Großschreibung: muss trotzdem die Gruppe treffen.
- MANAGERDOMAIN nennt eine Gruppe, die auf der Website keine DIRECT-Konten hat: Regel 2 greift.
- Gleichstand zweier Kandidaten mit je 3 SSPs: kein Sales House.
- Website ohne fremde DIRECT-Konten, nur RESELLER-Zeilen: alle Zeilen `intermediaer`, kein Sales House.
- Ein altes Aggregat (Oktober oder früher, alte Wegschlüssel) als `prev`: Kacheln dürfen nicht brechen.

---

### Task 1: Sales House je Website bestimmen

**Files:**
- Modify: `scripts/vermarkter.py`
- Test: `tests/test_vermarkter.py`

**Interfaces:**
- Produces: `MIN_SSPS`, `FACTOR`, `manager_keys(managerdomain: str, groups: dict, psl) -> set[str]` (zerlegt `a.de|www.B.de`, verdichtet über `registrable_domain`, bildet über `groups` auf Gruppen-IDs ab) und `pick_sales_house(candidates: dict[str, set[str]], managers: set[str]) -> tuple[set[str], str]` (Kandidat → Menge der SSPs; Rückgabe: Sales-House-IDs und Methode `"manager"`, `"ssps"` oder `""`).

- [ ] **Step 1: Failing Tests schreiben** in neuer Klasse `SalesHouseTests`:
  - `pick_sales_house({"a": {1,2,3}, "b": {1}}, set()) == ({"a"}, "ssps")`
  - `pick_sales_house({"a": {1,2,3}, "b": {1,2}}, set()) == (set(), "")`
  - `pick_sales_house({"a": {1,2}}, set()) == (set(), "")`
  - `pick_sales_house({"a": {1,2,3}, "b": {1,2,3}}, set()) == (set(), "")`
  - `pick_sales_house({"a": {1,2,3,4}, "b": {1}}, {"b"}) == ({"b"}, "manager")`
  - `pick_sales_house({"a": {1,2,3}}, {"x"}) == ({"a"}, "ssps")`
  - `pick_sales_house({"vertraulich": {1,2,3,4}}, set()) == (set(), "")`
  - `manager_keys("www.Stroeer.de|vermarkt.de", GROUPS, PSL) == {"stroeer", "vermarkt.de"}`, `manager_keys("", GROUPS, PSL) == set()`
- [ ] **Step 2:** `python -m unittest tests.test_vermarkter -v` → FAIL (ImportError).
- [ ] **Step 3:** Beide Funktionen und Konstanten in `scripts/vermarkter.py` umsetzen. `vertraulich` vor Regel 1 und 2 aus den Kandidaten nehmen.
- [ ] **Step 4:** `python -m unittest tests.test_vermarkter -v` → PASS.
- [ ] **Step 5:** Commit „Sales House je Website bestimmen“.

### Task 2: Aggregat auf neue Wege umstellen

**Files:**
- Modify: `scripts/aggregate_adstxt.py`
- Test: `tests/test_aggregate_adstxt.py`

**Interfaces:**
- Consumes: `pick_sales_house`, `manager_keys` aus Task 1.
- Produces (für Task 3):
  - `PATH_ORDER = ["selbst", "sales_house", "intermediaer", "google", "unbekannt"]`, steht wie bisher in `row_format.paths`.
  - Je Website zusätzlich `"sh": [IDs]` (sortiert) und `"shw": "manager" | "ssps" | ""`. `"v"` bleibt (alle fremden DIRECT-Inhaber).
  - Je Vermarkter zusätzlich `"sh_sites"` und `"int_sites"` (Zahl der Websites je Rolle, Summe = `sites`), `site_list`-Einträge werden `[domain, rank, 1 = Sales House / 0 = Intermediär]`.

- [ ] **Step 1: Tests anpassen und ergänzen.** Mit den vorhandenen Testdaten (`zeitung.de` hat MANAGERDOMAIN `stroeer.de`):
  - `s["zeitung.de"]["sh"] == ["stroeer"]`, `s["zeitung.de"]["shw"] == "manager"`
  - `["openx", "3", "N", "sales_house", "DIRECT"]` und `["pubmatic", "2", "N", "intermediaer", "DIRECT"]` und `["magnite", "5", "", "intermediaer", "DIRECT"]` in den Zeilen; `["openx", "4", "N", "google", "RESELLER"]` bleibt `google`.
  - Neuer Fall: zusätzliche Zeile `ln("pubmatic", "3", "RESELLER")` (Konto von stroeer.com über ein neues Index-Konto anlegen) wird `sales_house`.
  - `v["stroeer"]["sh_sites"] == 1`, `v["stroeer"]["int_sites"] == 0`, `v["vermarkt.de"]["int_sites"] == 1`, `v["stroeer"]["site_list"] == [["zeitung.de", 1000, 1]]`.
  - `m["10000"]["per_ssp"]["openx"] == {"alle": 1, "sales_house": 1}`.
  - `test_zeilen_auslagern`: Wegindex für openx 4 (google) ist jetzt 3, unverändert; pubmatic 1 (selbst) 0, unverändert.
- [ ] **Step 2:** `python -m unittest tests.test_aggregate_adstxt -v` → FAIL.
- [ ] **Step 3:** `build_adstxt` umbauen: erster Durchgang sammelt je Website Rohzeilen und Kandidaten (`owner_key` → SSPs aus DIRECT-Zeilen mit Rohweg `vermarkter`), dann `pick_sales_house(kandidaten, manager_keys(r["managerdomain"], groups, psl))`. Zweiter Durchgang: Rohweg `vermarkter` oder `reseller` → `sales_house`, wenn `owner_key` im Sales House liegt, sonst `intermediaer`. Vermarkter-Liste nur aus DIRECT-Zeilen mit Rohweg `vermarkter`, wie bisher.
- [ ] **Step 4:** `python -m unittest discover -s tests` → alle PASS.
- [ ] **Step 5:** Commit „Aggregat: Sales House und Intermediär“.

### Task 3: Dashboard

**Files:**
- Modify: `site/adstxt.js`, `site/style.css`

**Interfaces:**
- Consumes: Felder aus Task 2.

- [ ] **Step 1:** `PATHS` auf die neuen Schlüssel und Bezeichnungen umstellen (Farben: `sales_house` → `--role-both`, `intermediaer` → `--role-int`).
- [ ] **Step 2:** Vermarkter-Tabelle: Spalten „Websites“, „als Sales House“, „als Intermediär“, „davon Top 1.000“, SSPs; Auswahl „alle / mit Sales-House-Rolle / nur Intermediär“ neben dem Textfilter; Sortierung auch nach den neuen Spalten.
- [ ] **Step 3:** Detailansicht: Kennzahlen um beide Rollen ergänzen, in der Website-Liste die Rolle je Website kennzeichnen.
- [ ] **Step 4:** Website-Suche: Zeile „Exklusives Sales House“ mit Name und Methode („laut MANAGERDOMAIN“ / „nach Zahl der SSP-Konten“) oder „keins erkannt“. Kopfzeile „Reseller-Zeilen“ → „Zeilen mit RESELLER-Eintrag“.
- [ ] **Step 5:** Marktkennzahlen: Kachel-Text „Zeilen mit RESELLER-Eintrag“, Erklärsatz zur Reihenfolge der Wege anpassen. Hinweis „Die Einordnung ist geschätzt …“ im Vermarkter- und Markt-Reiter.
- [ ] **Step 6:** Prüfung im Browser mit lokalem Server (`.claude/launch.json`, „dashboard“) nach Task 4, Step 1: alle drei Reiter, Ströer-Detail, Suche nach einer Ströer-Website und einer Seedtag-Website, Handy-Breite. Konsole ohne Fehler. `grep -i reseller site/adstxt.js` zeigt nur noch `RESELLER`.
- [ ] **Step 7:** Commit „Dashboard: Sales House und Intermediär“.

### Task 4: Daten und Doku

**Files:**
- Modify: `README.md`, `data/aggregates/2026-11-adstxt.json`, `data/aggregates/2026-11-adstxt/*.json`

- [ ] **Step 1:** `python scripts/aggregate_adstxt.py 2026-11` → Meldung mit Zahl der Vermarkter, ohne Fehler. Stichprobe: Ströer `sh_sites` ≈ 125, Seedtag ≈ 50, Traffective ≈ 125.
- [ ] **Step 2:** README-Abschnitt zum ads.txt-Abgleich: Verkaufswege und Sales-House-Regel in wenigen Sätzen.
- [ ] **Step 3:** `python -m unittest discover -s tests` → alle PASS.
- [ ] **Step 4:** Commit „Daten 2026-11 neu aggregiert, README“. Hochladen erst nach Freigabe von Jens.
