# CR-02 – Kundenänderung Versandregel `HP-V2` (Termin 8)

**Kunde:** HansePack Handelsgesellschaft (fiktiv) · **Projekt:** `client-02` · **Ziel-Regelversion:** `HP-V2`  
**Ausgangsstand:** Tag `Q-BASE` (`dfb7604`, Regelversion `HP-V1`)  
**Verbindliche Quellen:** `Kundenbriefing_HansePack_de.md`, `Aufgabenblatt_Termin_08_de.md`, `fixtures/HansePack_Referenzfaelle.json`

---

## 1. Verbindlicher Kundenwunsch (`CR-02`)
> „Ab jetzt: Unter 400,00 Euro Warenwert nach Rabatt kostet der Versand 15,00 Euro. Ab einschließlich 400,00 Euro ist er frei. Rabatte, Rundung, Artikel und Validierung bleiben unverändert.“

---

## 2. Auswirkungsanalyse & Betroffene Dateien (`A1`, `B1`–`B3`)

Es besteht keine Pflicht zum Parallelbetrieb von `HP-V1` und `HP-V2` (der historische `HP-V1`-Stand bleibt über den Git-Tag `Q-BASE` = `dfb7604` dauerhaft reproduzierbar). Folgende drei Produktdateien müssen konsistent von `HP-V1` auf `HP-V2` umgestellt werden:

1. **`quotation.py` (Python-Fachlogik & Export):**
   - `calculate_quote(items: list[dict], rule_version: str = "HP-V2") -> dict`:
     - Standardwert `rule_version="HP-V2"`; erlaubt ist `"HP-V2"` (andere Werte werfen weiterhin `QuotationError(reason="invalid_rule_version", ...)`).
     - Neue Versandregel nach Abzug der Positionsrabatte (`goods_net_cents`):
       - `if goods_net_cents < 40000: shipping_cents = 1500`
       - `else: shipping_cents = 0` *(ab einschließlich `40000` Cent = `400,00 €` versandkostenfrei!)*
   - `build_export_payload(quote: dict) -> dict`:
     - Prüft `if quote["rule_version"] != "HP-V2": raise QuotationError(...)` und gibt das validierte Angebots-Dictionary zurück.
   - **Unverändert bleiben:** Artikelkatalog (`HP-BOX`, `HP-TAPE`, `HP-FILM`), Mengenvalidierung (`1–3` Positionen, `1–10000`, keine Duplikate/Floats/Bools, `E01`–`E10`), Rabattstaffel (`1–49: 0%`, `50–99: 5%`, `>=100: 10%`) und kaufmännische Rundung `(list_amount_cents * discount_percent + 50) // 100`.
2. **`app.py` (FastAPI-Backend):**
   - App-Titel auf `"HansePack Angebotsrechner (HP-V2)"` setzen.
   - `GET /api/catalog`: `"rule_version": "HP-V2"` zurückgeben.
   - `POST /api/quote`: Default `rule_version = data.get("rule_version", "HP-V2")`, Rückgabe `JSONResponse(content=quote)`.
   - `POST /api/quote/export`: Default `rule_version = data.get("rule_version", "HP-V2")` und Download-Header `Content-Disposition: attachment; filename="hansepack-angebot-HP-V2.json"`.
3. **`static/index.html` (Browser-Oberfläche):**
   - Sichtbare Regelversions-Anzeige `<span id="rule-version">HP-V2</span>`.
   - `collectPayload()` sendet `{ items, rule_version: 'HP-V2' }` (auch Request ohne explizites Feld muss per Default `HP-V2` nutzen).
   - `exportJSON()` speichert die Datei als `'hansepack-angebot-HP-V2.json'`.
   - Pflicht-Nettohinweis *„Nettobeträge – Lehrprojekt, kein verbindliches Angebot“* bleibt unverändert sichtbar.

---

## 3. Fachliche Grenzfälle für Code-Generierung & Review (`Q06`, `Q10`, `Q11`)

| Referenzfall | Eingabe | Warenwert nach Rabatt | Alt (`HP-V1`: `<50000` $\rightarrow$ `1200`) | Neu (`HP-V2`: `<40000` $\rightarrow$ `1500`) | Fachliche Bedeutung |
| :--- | :--- | ---: | ---: | ---: | :--- |
| **`Q06`** | `HP-BOX × 200` | `45000` ct *(Listenbetrag `50000` ct − 10 % Rabatt `5000` ct)* | Versand `1200` / Gesamt `46200` | **Versand `0` / Gesamt `45000`** | Versandschwelle wird **nach** Rabatt geprüft (`45000 >= 40000` $\rightarrow$ versandkostenfrei). |
| **`Q10`** | `HP-FILM × 32` | **`40000` ct** *(0 % Rabatt)* | Versand `1200` / Gesamt `41200` | **Versand `0` / Gesamt `40000`** | **Exakt auf der neuen Schwelle** (`400,00 €` inklusive Gleichheit $\rightarrow$ versandkostenfrei). |
| **`Q11`** | `HP-FILM × 31` | **`38750` ct** *(0 % Rabatt)* | Versand `1200` / Gesamt `39950` | **Versand `1500` / Gesamt `40250`** | **Knapp unter der Schwelle** (`387,50 € < 400,00 €` $\rightarrow$ neuer Versand `1500` ct). |
| **`Q01` / `Q03` / `Q12`** | Diverse `< 40000` ct | `250` / `11875` / `15875` ct | Versand `1200` | **Versand `1500`** (`1750` / `13375` / `17375` ct) | Alle Fälle unter 400 € erhalten 15,00 € Versand bei identischen Positionswerten. |
| **`Q07` / `Q08` / `Q13`** | `>= 40000` ct | `50000` / `48750` / `60562` ct | `0` / `1200` / `0` | **Versand `0`** (`50000` / `48750` / `60562` ct) | Alle Fälle ab 400 € sind versandkostenfrei. |

---

## 4. Betroffene Tests & Abnahmekriterien (`HP-AC08`, `HP-AC09`)
- `test_quotation.py`: Prüft alle `Q01`–`Q14` gegen `expected["HP-V2"]` aus `fixtures/HansePack_Referenzfaelle.json`, die drei Grenzfall-Assertions (`Q06`, `Q10`, `Q11`), alle `E01`–`E10` Fehlerfälle sowie die Export-Konsistenz.
- `test_api_webui.py`: Prüft `GET /` (Nettohinweis + `HP-V2`), `GET /api/catalog` (`rule_version == "HP-V2"`), `POST /api/quote` & `POST /api/quote/export` (`hansepack-angebot-HP-V2.json`) für `Q01`–`Q14` (`HP-V2`) und `E01`–`E10` (`HTTP 400`).
