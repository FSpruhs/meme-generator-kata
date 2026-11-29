---
name: ticket-tasks
description: "Workflow-Schritt 4: Zerlegt ein Prozess-Ticket in umsetzbare Tasks (vertikale Tracer-Bullet-Slices) als Checkliste im Ticket-Body (Stufe stage/4-bereit)."
---

# ticket-tasks

Vierter und letzter Schritt von Teil 1. **Argument: die Issue-Nummer unseres Tickets**
(z. B. `/ticket-tasks 3`). Zerlegt die Arbeit in **Tasks** und legt sie als Checkliste im
Ticket-Body ab. Danach ist das Ticket bereit zur Umsetzung.

Lies zuerst `docs/agents/ticket-workflow.md`.

## Ablauf

### 1. Kontext laden

- Unser Ticket lesen: `gh issue view <nr> --json number,title,body,labels`.
- **Strikte Label-Vorbedingung** (siehe `docs/agents/ticket-workflow.md`): Die aktuelle Stufe
  muss **exakt `stage/3-techplan`** sein. Ist sie es nicht, **tu nichts** — kein Subagent, keine
  Änderung. Melde das erwartete (`stage/3-techplan`) und das aktuelle Label und weise darauf hin,
  dass der Mensch das Label von Hand setzen muss, um abzuweichen. Dann stoppen.
- Eingabe sind **fachlicher Plan + technischer Plan** im Body.

### 2. Zerlegung in einem Subagenten

Starte einen Subagenten (Task-Tool, `general-purpose`) mit frischem Kontext. Pointer: unsere
Issue-Nummer und der Auftrag unten. Der Subagent gibt die fertige Markdown-Checkliste zurück.

Auftrag an den Subagenten:

> Lies fachlichen und technischen Plan im Ticket. Zerlege die Umsetzung in **Tracer-Bullet-Tasks**:
> jeder Task eine schmale, aber **vollständige** vertikale Scheibe durch alle Schichten (Logik,
> API, UI, Tests), für sich demonstrierbar/prüfbar und in einem frischen Kontextfenster machbar.
> Ein nötiges Prefactoring („erst die Änderung leicht machen, dann die leichte Änderung") kommt
> als erster Task. Bei einem breiten, rein mechanischen Refactor stattdessen expand–contract
> sequenzieren. Gib die Tasks **in Abhängigkeitsreihenfolge** aus (blockierende zuerst) und
> vermerke je Task, wovon er abhängt. Nutze die Vorlage unten, auf Deutsch.

<tasks-vorlage>

## Tasks

Reihenfolge = Abhängigkeitsreihenfolge (blockierende zuerst).

- [ ] **1. <Titel>** — was end-to-end funktioniert, aus Nutzersicht. _Hängt ab von: keine._
- [ ] **2. <Titel>** — … _Hängt ab von: 1._
- [ ] **3. <Titel>** — … _Hängt ab von: 1._

</tasks-vorlage>

Keine Dateipfade/Code-Schnipsel in die Tasks (veralten schnell); beschreibe das **Verhalten**.

### 3. Ergebnis ins Ticket schreiben

Im Body den Abschnitt `## Tasks` (Platzhalter) durch die Checkliste ersetzen, Rest unverändert:

```sh
gh issue edit <nr> --body-file <tmp.md>
```

### 4. Stufe weiterschalten

```sh
gh issue edit <nr> --remove-label "stage/3-techplan" --add-label "stage/4-bereit"
```

### 5. Melden

Die Tasks als nummerierte Liste zusammenfassen und darauf hinweisen, dass das Ticket damit
**bereit zum Review** ist. Nächster Schritt: `/ticket-review <nr>`.

## Hinweise

- Tasks leben als Checkliste **in diesem einen Ticket** — keine separaten Issues anlegen.
- Granularität: lieber wenige vollständige Scheiben als viele Schicht-Fragmente.
