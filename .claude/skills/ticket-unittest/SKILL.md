---
name: ticket-unittest
description: "Workflow-Schritt 7 (Teil 2): Schreibt Unit-Tests nach erwartetem Verhalten und führt alle Tests aus. Grün → E2E-Tester (stage/8-e2e). Rot → zurück an Implementer (stage/5-ready)."
---

# ticket-unittest

Unit-Tester in Teil 2. **Argument: die Issue-Nummer** (z. B. `/ticket-unittest 1`).

Lies zuerst `docs/agents/ticket-workflow.md`.

## Ablauf

### 1. Kontext + strikte Label-Vorbedingung

- Ticket lesen: `gh issue view <nr> --json number,title,body,labels`.
- Stufe muss **exakt `stage/7-unit`** sein. Sonst **tu nichts**: erwartetes/aktuelles Label
  melden, auf manuelles Setzen hinweisen, stoppen.
- Aus `## Umsetzung` den Worktree-Pfad/Branch holen. Eingabe fürs Testen: die
  **Akzeptanzkriterien** des fachlichen Plans.

### 2. Unit-Tests schreiben + ausführen (Subagent, im Worktree)

Starte einen Subagenten (Task-Tool, `general-purpose`) mit dem **Worktree** als
Arbeitsverzeichnis. Auftrag:

> Schreibe Unit-Tests in `tests/` **nach dem erwarteten Verhalten** aus den Akzeptanzkriterien,
> **nicht** nach dem vorhandenen Code. Orientiere dich am Stil bestehender Tests (`tests/`).
> Teste nicht nur Happy Path — auch die im Plan genannten Grenz-/Prüffälle. **Passe niemals
> einen Test an, nur damit er grün wird.** Führe dann alle Unit-Tests aus: `uv run pytest`.
> Committe die neuen Tests. Gib zurück: (a) Ergebnis `GRÜN` oder `ROT`, (b) bei Rot die
> relevante, gekürzte Fehlerausgabe und welche Akzeptanzkriterien betroffen sind.

### 3. Verzweigen nach Ergebnis

- **GRÜN:**
  - Verlauf-Zeile: `- Unit-Tester: alle Unit-Tests grün`.
  - Stufe weiter: `gh issue edit <nr> --remove-label "stage/7-unit" --add-label "stage/8-e2e"`.
  - Melden: grün, nächster Schritt `/ticket-e2e <nr>`.
- **ROT:**
  - Detail-Kommentar ans Ticket (mit Disclaimer): welche Tests scheitern, gekürzte Ausgabe,
    betroffene Akzeptanzkriterien.
  - Verlauf-Zeile: `- Unit-Tester: ROT → zurück an Implementer (siehe Kommentar <link>)`.
  - Handback: `gh issue edit <nr> --remove-label "stage/7-unit" --add-label "stage/5-ready"`.
  - Melden: rot, zurück an Implementer — nächster Schritt `/ticket-implement <nr>`.

### 4. Board-Spalte

- **GRÜN** (→ `stage/8-e2e`): bleibt **In progress** — nichts tun.
- **ROT** (→ `stage/5-ready`): Spalte wechselt In progress → **Ready** — Spalte auf Ready setzen
  (siehe Doc-Abschnitt „Board-Spalte mitziehen"). Fehlt der `project`-Scope: melden, Spalte lassen.

## Hinweise

- Nur Unit-Tests (ohne Server/Browser), die in `tests/` leben. E2E macht `ticket-e2e`.
- Rote Tests sind ein Fund, kein Fehler: sie gehen an den Implementer, nicht an den Test zurück.
