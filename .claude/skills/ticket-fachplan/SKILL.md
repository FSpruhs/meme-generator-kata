---
name: ticket-fachplan
description: "Workflow-Schritt 2: Fachliche Prüfung eines Prozess-Tickets. Erstellt den fachlichen Plan (kein Code) und schreibt ihn ins Ticket (Stufe stage/2-fachplan)."
---

# ticket-fachplan

Zweiter Schritt des Ticket-Workflows. **Argument: die Issue-Nummer unseres Tickets**
(z. B. `/ticket-fachplan 3`). Macht die fachliche Prüfung und legt den **fachlichen Plan** ab.
**Kein Code.**

Lies zuerst `docs/agents/ticket-workflow.md`.

## Ablauf

### 1. Kontext laden

- Unser Ticket lesen: `gh issue view <nr> --json number,title,body,labels`.
- Aus dem Body die Upstream-Nummer (Marker-Zeile) holen und den Upstream lesen:
  `gh issue view <n> -R BoP-haeger/meme-generator-kata`.
- **Strikte Label-Vorbedingung** (siehe `docs/agents/ticket-workflow.md`): Die aktuelle Stufe
  muss **exakt `stage/1-intake`** sein. Ist sie es nicht, **tu nichts** — kein Subagent, keine
  Änderung. Melde das erwartete (`stage/1-intake`) und das aktuelle Label und weise darauf hin,
  dass der Mensch das Label von Hand setzen muss, um abzuweichen. Dann stoppen.

### 2. Fachliche Prüfung in einem Subagenten

Starte einen Subagenten (Task-Tool, `general-purpose`) mit frischem Kontext, damit die Analyse
sauber bleibt. Gib ihm als Pointer: unsere Issue-Nummer, die Upstream-Issue-Nummer und den
Auftrag unten. Der Subagent **schreibt das Ergebnis nicht selbst ins Ticket**, sondern gibt den
fertigen Markdown-Abschnitt zurück.

Auftrag an den Subagenten:

> Erkunde das Repo (Domäne/Architektur stehen in `AGENTS.md`). Lies das Upstream-Issue als
> Quelle der Anforderung. Erstelle einen **fachlichen Plan** aus Nutzersicht — **keine
> technische Lösung, kein Code**. Nutze die Vorlage unten, auf Deutsch.

<fachplan-vorlage>

## Fachlicher Plan

### Problem

Das Problem aus Sicht der Nutzerin / des Nutzers.

### Lösung (fachlich)

Was die Nutzerin / der Nutzer am Ende tun oder sehen kann — fachlich, ohne Technik.

### User Stories

Eine nummerierte Liste im Format
„Als <Rolle> möchte ich <Fähigkeit>, damit <Nutzen>." Großzügig und vollständig.

### Akzeptanzkriterien

- [ ] Prüfbare, beobachtbare Kriterien (externes Verhalten, keine Implementierungsdetails).

### Nicht im Umfang

Was dieses Ticket bewusst **nicht** abdeckt.

### Offene fachliche Fragen

Punkte, die eine menschliche Entscheidung brauchen (leer lassen, wenn keine).

</fachplan-vorlage>

### 3. Ergebnis ins Ticket schreiben

Im Ticket-Body den Abschnitt `## Fachlicher Plan` (bisher Platzhalter) durch das Ergebnis des
Subagenten ersetzen. Die anderen Abschnitte unverändert lassen. Body als Ganzes neu setzen:

```sh
gh issue edit <nr> --body-file <tmp.md>
```

### 4. Stufe weiterschalten

```sh
gh issue edit <nr> --remove-label "stage/1-intake" --add-label "stage/2-fachplan"
```

### 5. Melden

Kurz zusammenfassen, was im fachlichen Plan steht, auf offene fachliche Fragen hinweisen und
`/ticket-techplan <nr>` als nächsten Schritt nennen.

## Hinweise

- Kein Code, keine Dateipfade, keine Technikentscheidungen — die kommen im technischen Plan.
- Wenn die Anforderung unklar ist: offene Fragen festhalten statt raten.
