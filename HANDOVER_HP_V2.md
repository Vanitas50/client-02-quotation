# Übergabe- & Abnahmeprotokoll – HansePack Angebotsrechner (`HP-V2`, Termin 8)

**Kunde:** HansePack Handelsgesellschaft (fiktiv) · **Projekt-ID:** `client-02`  
**Team:** PepeGroup (Team 3: David Pisarkiewicz, Maxim Bers, Lars Boos, Mehrose Farooq)  
**Aktueller Release-Tag:** **`HP-V2-v1.0`** (Regelversion `HP-V2`, Änderung `CR-02`)  
**Historischer Vorversions-Tag (`HP-V1`):** **`Q-BASE`** (`dfb7604`, Termin 7)

---

## 1. Gelieferter Funktionsumfang & Regelbeschreibung (`HP-AC01` bis `HP-AC09`)

1. **Neue Versandregel `HP-V2` (`CR-02`, `HP-AC08`):**
   - Warenwert nach Rabatt `< 40.000` Cent (`400,00 €`) $\rightarrow$ **`1.500` Cent (`15,00 €`) Versand**.
   - Warenwert nach Rabatt `>= 40.000` Cent (`400,00 €`, inklusive Gleichheit) $\rightarrow$ **`0` Cent Versand**.
   - Kritische Grenzfälle verifiziert:
     - **`Q06` (`HP-BOX × 200`):** `50.000` ct Liste − `5.000` ct Rabatt = `45.000` ct (`>= 40.000` ct) $\rightarrow$ Versand `0` ct, Gesamt `45.000` ct.
     - **`Q10` (`HP-FILM × 32`):** exakt `40.000` ct an der Schwelle $\rightarrow$ Versand `0` ct, Gesamt `40.000` ct.
     - **`Q11` (`HP-FILM × 31`):** `38.750` ct knapp unter der Schwelle $\rightarrow$ Versand `1.500` ct, Gesamt `40.250` ct.
2. **Erhaltener Fachbestand (`B2`):**
   - Artikelkatalog, Positions- und Rabattberechnung (`0 % / 5 % / 10 %`), kaufmännische Rundung (`ROUND_HALF_UP`) sowie alle 10 Fehlerfälle (`E01`–`E10`) arbeiten unverändert weiter.
3. **Konsistenz von Berechnung, Oberfläche & JSON-Export (`B3`):**
   - Weboberfläche (`GET /`), Katalog-Endpunkt (`GET /api/catalog`), Berechnungs-API (`POST /api/quote`) und JSON-Download (`POST /api/quote/export`, Dateiname `hansepack-angebot-HP-V2.json`) liefern identische Cent-Werte und `rule_version: "HP-V2"` sowie den sichtbaren Hinweis *„Nettobeträge – Lehrprojekt, kein verbindliches Angebot“*.

---

## 2. Eigenständiger Start & Test aus frischem Checkout (`B4`, `HP-AC01`)

```bash
git clone https://github.com/Vanitas50/client-02-quotation.git
cd client-02-quotation
python -m pip install -r requirements.txt
python -m pytest -v
uvicorn app:app --host 127.0.0.1 --port 8000
```

---

## 3. Technischer Freigabestatus vs. Kundenabnahme (`B6`, `D1`, `HP-AC09`)

- **Technische Team-Freigabe (PepeGroup):** ✅ **Technisch freigegeben** (Lars Boos am `2026-11-30` für Produktcode-Commit `6c3ca5c`, Tag `HP-V2-v1.0`; `68/68` Tests grün, Fresh-Clone verifiziert, Live-`uvicorn`-Check `Q12` bestanden, `0` bekannte technische Restmängel).
- **Formale Kundenabnahme (Dozent in Rolle HansePack):** ⏳ **Ausstehend** (Entscheidung erfolgt im Termin 8; keine Selbstbehauptung *„vom Kunden akzeptiert“*).
