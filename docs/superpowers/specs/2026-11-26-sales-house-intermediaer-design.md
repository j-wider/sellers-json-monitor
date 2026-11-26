# Exklusives Sales House und Intermediär

Ergänzung zu `2026-11-13-adstxt-vermarkter-design.md`. Ersetzt dort die Verkaufswege „über Vermarkter“ und „über Reseller“.

## Anlass

Die bisherige Regel macht jeden fremden Kontoinhaber einer DIRECT-Zeile zum Vermarkter. Netzwerke wie Seedtag, Rich Audience oder Plista lassen sich von Verlagen als DIRECT eintragen und stehen dadurch weit vor Ströer in der Vermarkter-Liste (Seedtag 612 Websites, Ströer 248, November 2026). Sie besitzen aber kein exklusives Inventar.

## Begriffe

- Vermarkter: jedes Unternehmen, das Produkte und Inventare vermarktet. Der Begriff sagt nichts darüber, wie das Unternehmen auf einer bestimmten Website auftritt.
- Exklusives Sales House: Der Vermarkter verkauft das Inventar einer Website exklusiv.
- Intermediär: Der Vermarkter kauft nicht-exklusives Inventar am Markt ein und nutzt es für seine Produkte.
- Das Wort „Reseller“ wird im Dashboard nicht mehr verwendet. `RESELLER` bleibt nur dort stehen, wo der wörtliche Eintrag aus der ads.txt gemeint ist.

## Entscheidungen

- Die Einordnung erfolgt je Website, nicht je Unternehmen. Ein Unternehmen kann auf einer Website Sales House und auf anderen Intermediär sein.
- Sie wird jeden Monat automatisch aus ads.txt und sellers.json berechnet. Es gibt keine von Hand gepflegte Liste. `config/vermarkter.json` bündelt weiterhin nur Domains eines Hauses.
- Der Kontotyp aus sellers.json (PUBLISHER, INTERMEDIARY, BOTH) wird nicht genutzt, weil die SSPs ihn zu uneinheitlich pflegen.
- Das Dashboard weist darauf hin, dass die Einordnung geschätzt ist.

## Regel je Website

Kandidaten sind die Inhaber fremder DIRECT-Konten auf der Website, gruppiert wie bisher über `owner_key`. Konten ohne Domain („vertraulich“) sind nie Kandidaten.

1. Nennt die ads.txt eine `MANAGERDOMAIN`, deren Gruppe unter den Kandidaten ist, ist diese Gruppe das Sales House. Bei mehreren Treffern sind es alle.
2. Sonst ist der Kandidat mit den meisten verschiedenen SSPs (über seine DIRECT-Zeilen) das Sales House, wenn er bei mindestens 3 SSPs vertreten ist und bei mindestens doppelt so vielen wie der zweitstärkste Kandidat.
3. Sonst hat die Website kein Sales House.

Die Schwellen (3 SSPs, Faktor 2) stehen als Konstanten im Code. Probelauf November 2026: Bei 1.143 von 1.632 Websites mit fremden Kandidaten wird ein Sales House erkannt. Anteil der Websites als Sales House: Traffective 89 %, MSO Digital 82 %, Ströer 50 %, Seedtag 8 %, Plista 0 %.

## Verkaufswege

| Verkaufsweg | Schlüssel | Regel |
|---|---|---|
| selbst verkauft | `selbst` | unverändert |
| über exklusives Sales House | `sales_house` | Konto gehört dem Sales House der Website, egal ob DIRECT oder RESELLER |
| über Intermediär | `intermediaer` | jede andere Zeile mit bekanntem Konto, also fremde DIRECT-Konten ohne Sales-House-Rolle und alle übrigen RESELLER-Zeilen |
| über Google-Bidding | `google` | unverändert |
| unbekannt | `unbekannt` | unverändert |

Reihenfolge für „direktester Weg“ je SSP: selbst, Sales House, Intermediär, Google, unbekannt.

## Dashboard

- Vermarkter-Reiter: Die Tabelle zeigt je Vermarkter „Websites gesamt“, „davon als Sales House“ und „davon als Intermediär“. Ein Filter wählt „alle“, „mit Sales-House-Rolle“ oder „nur Intermediär“. Die Detailansicht markiert in der Website-Liste, in welcher Rolle der Vermarkter auftritt. Die Vermarkter-Liste umfasst wie bisher die Inhaber fremder DIRECT-Konten.
- Website-Suche: Der Kopf nennt das erkannte Sales House und wie es erkannt wurde („laut MANAGERDOMAIN“ oder „nach Zahl der SSP-Konten“). Die Spalte Verkaufsweg nutzt die neuen Bezeichnungen.
- Marktkennzahlen: Die Balken je SSP nutzen die neuen Wege. Die Kachel zu RESELLER-Zeilen heißt „Zeilen mit RESELLER-Eintrag“.
- Ein Hinweis erklärt die Regel in zwei Sätzen und dass die Einordnung geschätzt ist.

## Daten

- Das November-Aggregat wird mit der neuen Regel neu erzeugt. Rohdaten müssen dafür nicht neu abgerufen werden.
- Vormonatsvergleiche betreffen nur die Kacheln, deren Bedeutung gleich bleibt. Die Balken je SSP haben keinen Vormonatsvergleich.

## Tests

- Sales House über MANAGERDOMAIN, auch wenn ein anderer Kandidat mehr SSPs hat.
- Sales House über SSP-Zahl: 3 SSPs gegen 1 ja, 3 gegen 2 nein, 2 gegen 0 nein.
- Vertrauliche Konten werden nie Sales House.
- RESELLER-Zeile des Sales House zählt als `sales_house`, RESELLER-Zeile eines anderen als `intermediaer`.
- Zählung „davon als Sales House / als Intermediär“ in der Vermarkter-Liste.

## Grenzen

- Kleine Websites, die nur ein Netzwerk mit drei SSP-Konten eintragen, gelten als dessen Sales House (Seedtag: 50 Fälle im November).
- Sales Houses, die ihre Konten auf die Domain des Verlags laufen lassen, erscheinen als „selbst verkauft“ und nicht als Sales House.
