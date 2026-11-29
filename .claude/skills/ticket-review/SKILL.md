---
name: ticket-review
description: "Workflow-Schritt 5: Gleicht den kompletten Plan eines Prozess-Tickets (fachlich + technisch + Tasks) mit dem echten Repo ab. Freigabe → stage/5-ready, sonst Nacharbeit-Hinweise ins Ticket → stage/4-nacharbeit."
---

# ticket-review

Fünfter Schritt des Ticket-Workflows. **Argument: die Issue-Nummer unseres Tickets**
(z. B. `/ticket-review 1`). Ein Reviewer-Agent prüft den **gesamten Plan** noch einmal gegen
das vorhandene Repo und entscheidet: freigeben oder zur Nacharbeit zurück.

Lies zuerst `docs/agents/ticket-workflow.md`.

## Ablauf

### 1. Kontext laden

- Unser Ticket lesen: `gh issue view <nr> --json number,title,body,labels`.
- **Strikte Label-Vorbedingung**: Die aktuelle Stufe muss **exakt `stage/4-bereit`** sein. Ist
  sie es nicht, **tu nichts** — keine Analyse, keine Änderung. Melde das erwartete
  (`stage/4-bereit`) und das aktuelle Label und weise darauf hin, dass der Mensch das Label von
  Hand setzen muss, um abzuweichen. Dann stoppen.
- Eingabe sind **fachlicher Plan + technischer Plan + Tasks** im Body.

### 2. Review in einem Subagenten

Starte einen Subagenten (Task-Tool, `general-purpose`) mit frischem Kontext. Pointer: unsere
Issue-Nummer und der Auftrag unten. Der Subagent gibt ein **Verdikt** und einen fertigen
Markdown-Abschnitt zurück, schreibt aber **nicht selbst** ins Ticket.

Auftrag an den Subagenten:

> Du bist Ticket-Reviewer. Lies den vollständigen Plan im Ticket (fachlicher Plan, technischer
> Plan, Tasks). Gleiche ihn **gründlich mit dem echten Repo** ab: Stimmen die genannten Module,
> Seams, Tests und Annahmen mit dem tatsächlichen Code (`src/meme_generator/`, `tests/`, `e2e/`,
> `AGENTS.md`)? Ist der fachliche Plan vollständig durch Tasks abgedeckt? Sind die Tasks
> vertikale, in sich prüfbare Scheiben in sinnvoller Reihenfolge? Gibt es Widersprüche, Lücken,
> überholte Referenzen oder Risiken ohne Antwort?
>
> Entscheide **genau eines**:
> - **FREIGABE**, wenn der Plan stimmig und umsetzungsreif ist.
> - **NACHARBEIT**, wenn etwas fehlt oder nicht zum Repo passt.
>
> Beginne deine Antwort mit einer Zeile `VERDIKT: FREIGABE` **oder** `VERDIKT: NACHARBEIT`,
> gefolgt vom Markdown-Abschnitt unten (auf Deutsch, reines Markdown).

<review-vorlage>

## Review

**Ergebnis:** Freigabe _oder_ Nacharbeit nötig — _(Datum/Stufe)_

**Abgeglichen mit dem Repo:** kurz, was geprüft wurde (Module, Tests, Annahmen).

**Befunde:**

- Bei Freigabe: was den Plan tragfähig macht; optional kleinere Hinweise für die Umsetzung.
- Bei Nacharbeit: konkrete, umsetzbare Punkte — **was** fehlt/nicht passt und **wo** im Plan
  (fachlich / technisch / Tasks), jeweils mit der nötigen Korrektur.

</review-vorlage>

### 3. Ergebnis ins Ticket schreiben

Im Body den Abschnitt `## Review` (Platzhalter) durch das Ergebnis des Subagenten ersetzen, Rest
unverändert:

```sh
gh issue edit <nr> --body-file <tmp.md>
```

### 4. Stufe weiterschalten — je nach Verdikt

- **FREIGABE:**
  ```sh
  gh issue edit <nr> --remove-label "stage/4-bereit" --add-label "stage/5-ready"
  ```
- **NACHARBEIT:**
  ```sh
  gh issue edit <nr> --remove-label "stage/4-bereit" --add-label "stage/4-nacharbeit"
  ```

**Board-Spalte:** Bei **FREIGABE** wechselt die Spalte Backlog → **Ready** — Spalte auf Ready setzen
(siehe Doc-Abschnitt „Board-Spalte mitziehen"). Bei NACHARBEIT bleibt sie Backlog (nichts tun).
Fehlt der `project`-Scope: melden, Spalte unverändert lassen.

### 5. Melden

- Bei Freigabe: melden, dass das Ticket **freigegeben** (Ready) ist — Ende von Teil 1.
- Bei Nacharbeit: die Befunde zusammenfassen und erklären, dass das Ticket nun auf
  `stage/4-nacharbeit` steht. Es geht erst weiter, wenn **du** das Label von Hand auf die Stufe
  zurücksetzt, deren Schritt wiederholt werden soll (z. B. `stage/2-fachplan`).

## Hinweise

- Der Reviewer schreibt **keinen Code** und ändert die Pläne nicht selbst — er bewertet nur und
  notiert Nacharbeit.
- Kommt das Ticket nach Nacharbeit erneut auf `stage/4-bereit`, ersetzt ein neuer Lauf den
  `## Review`-Abschnitt mit dem aktuellen Verdikt.
