# client-02-quotation – HansePack Angebotsrechner (`HP-V2`)

Eigenständiges Produkt-Repository für **Kundenprojekt 02 (HansePack)**, Termine 6–8 im Kurs *Agentic AI Software Factory* (HAW Hamburg), Team 3 / PepeGroup.

- **Factory-Repository:** https://github.com/BohdanBerlev/agentic_ai_peppe
- **Vorheriges Kundenprojekt (Nordwerk):** https://github.com/DavidPisark/Nordwerk-Industrie-Service-Website
- **Aktuelle Regelversion (Termin 8 / `CR-02`):** **`HP-V2`** *(Release-Tag: `HP-V2-v1.0`)*
- **Historischer Stand Termin 7 (`HP-V1`):** dauerhaft reproduzierbar über Git-Tag **`Q-BASE`** (`dfb7604`)

---

## Verbindliche Fachregeln (`HP-V2`, Stand `CR-02`)

1. **Katalog (`fixtures/HansePack_Katalog.json`, unverändert):**
   - `HP-BOX` (Versandkarton): `250` Cent (`2,50 €`)
   - `HP-TAPE` (Klebeband): `400` Cent (`4,00 €`)
   - `HP-FILM` (Stretchfolie): `1250` Cent (`12,50 €`)
2. **Positionen & Validierung (`E01`–`E10`, unverändert):** 1–3 Positionen, jede SKU höchstens einmal, ganzzahlige Mengen `1–10.000` (keine Strings, Floats, Bools oder Duplikate).
3. **Mengenrabatt & kaufmännische Rundung (unverändert):**
   - Je Position auf den gesamten Listenbetrag: `1–49` Stück `0 %`, `50–99` Stück `5 %`, ab `100` Stück `10 %`.
   - Kaufmännische Rundung `ROUND_HALF_UP`: `(list_amount_cents * discount_percent + 50) // 100`.
4. **Versandregel `HP-V2` (`CR-02`, neu ab Termin 8):**
   - Geprüft auf den **Warenwert nach Rabatt** (`goods_net_cents`):
   - **Unter `40.000` Cent (`400,00 €`):** `1.500` Cent (`15,00 €`) Versand.
   - **Ab einschließlich `40.000` Cent (`400,00 €`):** `0` Cent (versandkostenfrei).
5. **Nettokennzeichnung:** Alle Beträge sind simulierte Nettobeträge in `EUR` (*„Nettobeträge – Lehrprojekt, kein verbindliches Angebot“*).

---

## Kundenfixtures (unverändert)

`fixtures/HansePack_Katalog.json` und `fixtures/HansePack_Referenzfaelle.json` sind unveränderte Kopien aus `MARS-Group-HAW/agentic_ai`, Commit `f66013c` (SHA-256 in `fixtures/SHA256SUMS`).

---

## Voraussetzungen, Start und Tests (ohne Factory & ohne LLM)

Voraussetzung: **Python 3.12+**. Das Produkt benötigt weder Factory noch LLM oder Datenbank.

### 1. Abhängigkeiten installieren
```bash
python -m pip install -r requirements.txt
```

### 2. Weboberfläche starten (FastAPI + JSON-Export `hansepack-angebot-HP-V2.json`)
```bash
uvicorn app:app --host 127.0.0.1 --port 8000
```
Danach im Browser öffnen: `http://127.0.0.1:8000/`

### 3. CLI-Aufruf (direkte Python-Fachlogik)
```bash
python quotation.py HP-BOX 50
```

### 4. Vollständige Produkttests ausführen (`Q01`–`Q14` unter `HP-V2`, `Q06`/`Q10`/`Q11`, `E01`–`E10`, UI & Export)
```bash
python -m pytest -v
```

Übergabe- und Abnahmedokumentation: [`HANDOVER_HP_V2.md`](HANDOVER_HP_V2.md) · Änderungsspezifikation: [`issue_cr02.md`](issue_cr02.md).
