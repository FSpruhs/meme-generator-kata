---
name: ticket-implreview
description: "Workflow-Schritt 9 (Teil 2): Reviewt die fertige Implementierung — fachliche Abdeckung + Qualitäts-Gates (ruff/pyright). Zufrieden → PR-Schreiber (stage/10-in-review). Sonst → Implementer (stage/5-ready)."
---

# ticket-implreview

Implementierungs-Reviewer in Teil 2. **Argument: die Issue-Nummer** (z. B. `/ticket-implreview 1`).
Bewertet die **Umsetzung** (nicht mehr den Plan).

Lies zuerst `docs/agents/ticket-workflow.md`.

## Ablauf

### 1. Kontext + strikte Label-Vorbedingung

- Ticket lesen: `gh issue view <nr> --json number,title,body,labels`.
- Stufe muss **exakt `stage/9-impl-review`** sein. Sonst **tu nichts**: erwartetes/aktuelles
  Label melden, auf manuelles Setzen hinweisen, stoppen.
- Aus `## Umsetzung` Worktree/Branch holen. Vergleichsmaßstab: fachlicher Plan +
  Akzeptanzkriterien.

### 2. Review (Subagent, im Worktree)

Starte einen Subagenten (Task-Tool, `general-purpose`) mit dem **Worktree** als
Arbeitsverzeichnis. Auftrag:

> Reviewe die Implementierung auf diesem Branch gegen den fachlichen Plan des Tickets.
> Prüfe **zwei Dinge**:
> 1. **Fachliche Abdeckung:** Ist jedes Akzeptanzkriterium tatsächlich umgesetzt (im Code
>    nachvollziehbar, durch Tests gedeckt)?
> 2. **Code-Qualität / Gates:** Führe aus und verlange grün:
>    `uv run ruff check .`, `uv run ruff format --check .`, `uv run pyright`.
>    Dazu allgemeine Best Practices (Lesbarkeit, Struktur, keine toten Pfade, passt zum Repo-Stil).
> **Schreibe/ändere keinen Code.** Entscheide genau eines:
> - `ZUFRIEDEN`, wenn fachlich vollständig **und** alle Gates grün **und** keine ernsten Mängel.
> - `UNZUFRIEDEN` sonst.
> Gib zurück: die Verdikt-Zeile `VERDIKT: ZUFRIEDEN|UNZUFRIEDEN`, den Gate-Status, und bei
> Unzufriedenheit eine Liste konkreter, umsetzbarer Mängel (was + wo + nötige Korrektur).

### 3. Verzweigen nach Verdikt

- **ZUFRIEDEN:**
  - Verlauf-Zeile: `- Impl-Reviewer: zufrieden (Gates grün, fachlich vollständig)`.
  - Stufe weiter:
    `gh issue edit <nr> --remove-label "stage/9-impl-review" --add-label "stage/10-in-review"`.
  - Melden: in Review geschoben, nächster Schritt `/ticket-pr <nr>`.
- **UNZUFRIEDEN:**
  - Detail-Kommentar ans Ticket (mit Disclaimer): die Mängel-Liste, Gate-Status.
  - Verlauf-Zeile: `- Impl-Reviewer: unzufrieden → zurück an Implementer (siehe Kommentar <link>)`.
  - Handback:
    `gh issue edit <nr> --remove-label "stage/9-impl-review" --add-label "stage/5-ready"`.
  - Melden: zurück an Implementer — nächster Schritt `/ticket-implement <nr>`.

### 4. Board-Spalte

- **ZUFRIEDEN** (→ `stage/10-in-review`): Spalte wechselt In progress → **In review** — Spalte auf
  In review setzen.
- **UNZUFRIEDEN** (→ `stage/5-ready`): Spalte wechselt In progress → **Ready** — Spalte auf Ready
  setzen.

Beides gemäß Doc-Abschnitt „Board-Spalte mitziehen". Fehlt der `project`-Scope: melden, Spalte
unverändert lassen.

## Hinweise

- Reviewer schreibt keinen Code; er bewertet und notiert.
- Die drei Tooling-Gates sind hart: ist eines rot, ist das Verdikt `UNZUFRIEDEN`.
