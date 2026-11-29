---
name: ticket-techplan
description: "Workflow-Schritt 3: Technische Prüfung eines Prozess-Tickets. Erstellt den technischen Plan (Module, Seams, Risiken — kein Code) und schreibt ihn ins Ticket (Stufe stage/3-techplan)."
---

# ticket-techplan

Dritter Schritt des Ticket-Workflows. **Argument: die Issue-Nummer unseres Tickets**
(z. B. `/ticket-techplan 3`). Macht die technische Prüfung und legt den **technischen Plan** ab.
**Noch kein Code** — nur der Plan, *wie* implementiert würde.

Lies zuerst `docs/agents/ticket-workflow.md`.

## Ablauf

### 1. Kontext laden

- Unser Ticket lesen: `gh issue view <nr> --json number,title,body,labels`.
- **Strikte Label-Vorbedingung** (siehe `docs/agents/ticket-workflow.md`): Die aktuelle Stufe
  muss **exakt `stage/2-fachplan`** sein. Ist sie es nicht, **tu nichts** — kein Subagent, keine
  Änderung. Melde das erwartete (`stage/2-fachplan`) und das aktuelle Label und weise darauf hin,
  dass der Mensch das Label von Hand setzen muss, um abzuweichen. Dann stoppen.
- Der **fachliche Plan** im Body ist die Eingabe für den Subagenten.

### 2. Technische Prüfung in einem Subagenten

Starte einen Subagenten (Task-Tool, `general-purpose`) mit frischem Kontext. Pointer: unsere
Issue-Nummer und der Auftrag unten. Der Subagent gibt den fertigen Markdown-Abschnitt zurück,
schreibt aber **nicht selbst** ins Ticket.

Auftrag an den Subagenten:

> Lies den fachlichen Plan im Ticket als Vorgabe. Erkunde den Code (`AGENTS.md` → Abschnitt
> „Aufbau" nennt die Module). Erarbeite einen **technischen Plan**: *wie* lässt sich die
> Anforderung umsetzen. Bevorzuge bestehende Seams; schlage die **wenigsten, höchstgelegenen**
> Test-Seams vor. **Schreibe keinen Code**; Dateipfade nur dort nennen, wo sie eine Entscheidung
> festhalten. Nutze die Vorlage unten, auf Deutsch.

<techplan-vorlage>

## Technischer Plan

### Betroffene Module

Welche Module aus `src/meme_generator/` (und ggf. `tests/`, `e2e/`) berührt werden und warum.

### Lösungsskizze

Der technische Ansatz in Prosa: Datenfluss, geänderte/neue Schnittstellen, Entscheidungen.

### Test-Seams

An welchen Nahtstellen getestet wird (möglichst eine), und welche vorhandenen Tests als Vorbild
dienen (`tests/` = ohne Server/Browser, `e2e/` = echter Server/Browser).

### Risiken & Kompromisse

Wo es wehtun kann: Grenzfälle, Performance, Kompatibilität, offene technische Entscheidungen.

</techplan-vorlage>

### 3. Ergebnis ins Ticket schreiben

Im Body den Abschnitt `## Technischer Plan` (Platzhalter) durch das Ergebnis ersetzen, Rest
unverändert:

```sh
gh issue edit <nr> --body-file <tmp.md>
```

### 4. Stufe weiterschalten

```sh
gh issue edit <nr> --remove-label "stage/2-fachplan" --add-label "stage/3-techplan"
```

### 5. Melden

Kernansatz und Risiken kurz zusammenfassen, `/ticket-tasks <nr>` als nächsten Schritt nennen.

## Hinweise

- Der fachliche Plan ist bindend; Abweichungen als offene Frage markieren, nicht still umdeuten.
- Kein Code schreiben. Das ist Teil 2 des Workflows.
