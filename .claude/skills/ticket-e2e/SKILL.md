---
name: ticket-e2e
description: "Workflow-Schritt 8 (Teil 2): Schreibt E2E-Tests nach erwartetem Verhalten und führt sie aus. Grün → Impl-Reviewer (stage/9-impl-review). Rot → zurück an Implementer (stage/5-ready)."
---

# ticket-e2e

E2E-Tester in Teil 2. **Argument: die Issue-Nummer** (z. B. `/ticket-e2e 1`).

Lies zuerst `docs/agents/ticket-workflow.md`.

## Ablauf

### 1. Kontext + strikte Label-Vorbedingung

- Ticket lesen: `gh issue view <nr> --json number,title,body,labels`.
- Stufe muss **exakt `stage/8-e2e`** sein. Sonst **tu nichts**: erwartetes/aktuelles Label
  melden, auf manuelles Setzen hinweisen, stoppen.
- Aus `## Umsetzung` Worktree/Branch holen. Eingabe: die **Akzeptanzkriterien**.

### 2. E2E-Tests schreiben + ausführen (Subagent, im Worktree)

Starte einen Subagenten (Task-Tool, `general-purpose`) mit dem **Worktree** als
Arbeitsverzeichnis. Auftrag:

> Schreibe E2E-Tests in `e2e/` **nach dem erwarteten Verhalten** aus den Akzeptanzkriterien,
> **nicht** nach dem Code. Orientiere dich am Stil bestehender E2E-Tests (`e2e/`, HTTP und/oder
> Browser über pytest-playwright; die `base_url`-Fixture startet den Server). Decke die im Plan
> genannten Prüffälle end-to-end ab. **Passe niemals einen Test an, nur damit er grün wird.**
> Führe dann aus: `uv run pytest e2e`. Committe die neuen Tests. Gib zurück: (a) `GRÜN` oder
> `ROT`, (b) bei Rot die gekürzte Fehlerausgabe und betroffene Akzeptanzkriterien.

Hinweis: Chromium muss installiert sein (`uv run playwright install chromium`) — bei Bedarf im
Subagenten einmalig ausführen.

### 3. Verzweigen nach Ergebnis

- **GRÜN:**
  - Verlauf-Zeile: `- E2E-Tester: alle E2E-Tests grün`.
  - Stufe weiter:
    `gh issue edit <nr> --remove-label "stage/8-e2e" --add-label "stage/9-impl-review"`.
  - Melden: grün, nächster Schritt `/ticket-implreview <nr>`.
- **ROT:**
  - Detail-Kommentar ans Ticket (mit Disclaimer): scheiternde Tests, gekürzte Ausgabe,
    betroffene Akzeptanzkriterien.
  - Verlauf-Zeile: `- E2E-Tester: ROT → zurück an Implementer (siehe Kommentar <link>)`.
  - Handback: `gh issue edit <nr> --remove-label "stage/8-e2e" --add-label "stage/5-ready"`.
  - Melden: rot, zurück an Implementer — nächster Schritt `/ticket-implement <nr>`.

### 4. Board-Spalte

- **GRÜN** (→ `stage/9-impl-review`): bleibt **In progress** — nichts tun.
- **ROT** (→ `stage/5-ready`): Spalte wechselt In progress → **Ready** — Spalte auf Ready setzen
  (siehe Doc-Abschnitt „Board-Spalte mitziehen"). Fehlt der `project`-Scope: melden, Spalte lassen.

## Hinweise

- E2E-Tests leben in `e2e/` und laufen gegen einen echten Server (HTTP/Browser).
- Rote Tests gehen an den Implementer zurück, nicht an den Test.
