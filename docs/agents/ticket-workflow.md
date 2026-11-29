# Ticket-Workflow

Gemeinsame Konfiguration für alle Schritt-Skills. Jedes Skill liest diese Datei zuerst.

- **Teil 1 (Ticket vorbereiten):** `ticket-pull`, `ticket-fachplan`, `ticket-techplan`,
  `ticket-tasks`, `ticket-review`.
- **Teil 2 (Implementierung):** `ticket-implement`, `ticket-unittest`, `ticket-e2e`,
  `ticket-implreview`, `ticket-pr`.

## Überblick

Durchgezogen = Vorwärtspfad (Kantenbeschriftung = auslösendes Skill). Gestrichelt = Handback:
rote Tests / unzufriedener Review zurück auf `stage/5-ready`, bzw. die **manuelle** Nacharbeit aus
`stage/4-nacharbeit` (nur der Mensch setzt dort das Label zurück).

```mermaid
flowchart TD
    up([Upstream-Ticket F1–F10]) -->|ticket-pull| s1[stage/1-intake]

    subgraph T1 [Teil 1 · Ticket vorbereiten]
        s1 -->|ticket-fachplan| s2[stage/2-fachplan]
        s2 -->|ticket-techplan| s3[stage/3-techplan]
        s3 -->|ticket-tasks| s4[stage/4-bereit]
        s4 -->|"ticket-review: Freigabe"| s5[stage/5-ready]
        s4 -->|"ticket-review: Ablehnung"| nach[stage/4-nacharbeit]
    end

    subgraph T2 [Teil 2 · Implementierung]
        s5 -->|"ticket-implement: Start"| s6[stage/6-in-arbeit]
        s6 -->|"ticket-implement: fertig"| s7[stage/7-unit]
        s7 -->|"ticket-unittest: grün"| s8[stage/8-e2e]
        s8 -->|"ticket-e2e: grün"| s9[stage/9-impl-review]
        s9 -->|"ticket-implreview: zufrieden"| s10[stage/10-in-review]
        s10 -->|ticket-pr| s11([stage/11-pr-offen · PR offen])
    end

    nach -.->|"Mensch setzt Label zurück (z. B. 2/3/4)"| s2
    s7 -.->|"Unit rot"| s5
    s8 -.->|"E2E rot"| s5
    s9 -.->|"unzufrieden"| s5
```

## Die zwei Repos

| Rolle | Repo | Zugriff |
| ----- | ---- | ------- |
| **Ticket-Quelle** (Upstream) | `BoP-haeger/meme-generator-kata` | nur lesen |
| **Unser Board** (Prozess + Umsetzung) | `FSpruhs/meme-generator-kata` | lesen + schreiben |

Im Upstream liegen die Original-Anforderungen als Issues F1–F10; **Issue-Nummer = F-Nummer**.
Die Prio steht dort als Label `Prio 1`–`Prio 4` (1 = höchste). Lesen aus dem Upstream:
`gh issue view <n> -R BoP-haeger/meme-generator-kata`.

Auf **unserem** Board wird je Upstream-Ticket genau **ein** Issue angelegt. Dieses eine Issue
sammelt den gesamten Prozess: fachlicher Plan, technischer Plan, Tasks, Review. Nichts wird in
separate Issues ausgelagert.

## Label = Prozess-Stufe

Genau **ein** `stage/*`-Label pro Ticket; es wandert mit jedem Schritt. Dazu **ein** `prio/*`-Label,
das die Upstream-Prio durchreicht und bleibt.

| Stufe | Label | gesetzt von |
| ----- | ----- | ----------- |
| gespiegelt, wartet auf fachliche Prüfung | `stage/1-intake` | `ticket-pull` |
| fachlicher Plan steht | `stage/2-fachplan` | `ticket-fachplan` |
| technischer Plan steht | `stage/3-techplan` | `ticket-techplan` |
| Plan vollständig, bereit zum Review | `stage/4-bereit` | `ticket-tasks` |
| Review bestanden, freigegeben (Ready) | `stage/5-ready` | `ticket-review` (Freigabe) |
| Review verlangt Nacharbeit | `stage/4-nacharbeit` | `ticket-review` (Ablehnung) |
| **Teil 2** — Implementierung läuft (in progress) | `stage/6-in-arbeit` | `ticket-implement` (Start) |
| Unit-Tests ausstehend | `stage/7-unit` | `ticket-implement` (fertig) |
| E2E-Tests ausstehend (Unit grün) | `stage/8-e2e` | `ticket-unittest` (grün) |
| Implementierungs-Review ausstehend (Tests grün) | `stage/9-impl-review` | `ticket-e2e` (grün) |
| Impl-Review bestanden, an PR-Schreiber | `stage/10-in-review` | `ticket-implreview` (zufrieden) |
| PR erstellt (Endzustand) | `stage/11-pr-offen` | `ticket-pr` |

`stage/5-ready` ist Doppelzustand: Einstieg in Teil 2 **und** Handback-Ziel — jeder Tester/Reviewer
setzt es bei Rot/Unzufriedenheit zurück, der Implementer übernimmt von dort erneut.

Stufenwechsel = altes `stage/*`-Label entfernen, neues setzen:

```sh
gh issue edit <nr> --remove-label "stage/1-intake" --add-label "stage/2-fachplan"
```

Prio-Labels: `prio/1`–`prio/4`.

## Board-Spalte mitziehen

Zusätzlich zum Label spiegelt jeder Stufenwechsel die **Board-Spalte** (GitHub-Projects-„Status"-Feld)
des Tickets. Das Board hat fünf grobe Spalten; die elf Stufen werden darauf abgebildet:

| Board-Spalte | `stage/*`-Labels |
| ------------ | ---------------- |
| **Backlog** | `1-intake`, `2-fachplan`, `3-techplan`, `4-bereit`, `4-nacharbeit` |
| **Ready** | `5-ready` |
| **In progress** | `6-in-arbeit`, `7-unit`, `8-e2e`, `9-impl-review` |
| **In review** | `10-in-review`, `11-pr-offen` |
| **Done** | — (erst nach Merge durch den Menschen) |

Setzt ein Schritt ein neues Label, setzt er — **nur wenn sich die Spalte dadurch ändert** — auch das
Status-Feld. Die dafür nötigen IDs (stabil für dieses Board, Projekt
`@FSpruhs's meme-generator`):

| Zweck | ID |
| ----- | -- |
| Projekt (`--project-id` / Nr. `5`, Owner `FSpruhs`) | `PVT_kwHOBF-A8M4Bts7L` |
| Status-Feld (`--field-id`) | `PVTSSF_lAHOBF-A8M4Bts7Lzhr1Gdc` |
| Option Backlog | `f75ad846` |
| Option Ready | `61e4505c` |
| Option In progress | `47fc9ee4` |
| Option In review | `df73e18b` |
| Option Done | `98236657` |

Die Item-ID (karten-, nicht issue-bezogen) hängt vom Ticket ab und wird zur Laufzeit geholt:

```sh
# Item-ID der Karte zu Issue <nr> finden:
gh project item-list 5 --owner FSpruhs --format json \
  | python3 -c "import sys,json;print(next(i['id'] for i in json.load(sys.stdin)['items'] if i.get('content',{}).get('number')==<nr>))"

# Spalte setzen (Beispiel: In progress):
gh project item-edit --id <ITEM_ID> --project-id PVT_kwHOBF-A8M4Bts7L \
  --field-id PVTSSF_lAHOBF-A8M4Bts7Lzhr1Gdc --single-select-option-id 47fc9ee4
```

Voraussetzung: der `gh`-Token braucht den `project`-Scope (`gh auth refresh -s project --hostname github.com`).
Fehlt er, meldet das Skill das und lässt die Spalte unverändert — die Labels bleiben Quelle der
Wahrheit, die Spalte ist nur Spiegel.

## Strikte Label-Vorbedingung (gilt für ALLE Schritt-Skills)

Jeder Schritt hat genau **ein erwartetes Eingangs-Label**. Trägt das Ticket dieses Label nicht
**exakt**, tut das Skill **nichts**: kein Subagent, keine Analyse, keine Body- oder
Label-Änderung. Es meldet nur,

- welches `stage/*`-Label der Schritt erwartet, und
- welches gerade gesetzt ist,

und weist darauf hin, dass der Mensch das Label **von Hand** setzen muss, um bewusst vom Ablauf
abzuweichen. **Kein „soll ich überschreiben?"-Nachfragen** — die Richtungsentscheidung trifft
ausschließlich der Mensch über das Label. So bleibt der Ablauf streng an der Label-Maschine.

| Skill | erwartet (Eingang) | setzt (Ausgang) |
| ----- | ------------------ | --------------- |
| `ticket-pull` | — (legt neu an) | `stage/1-intake` |
| `ticket-fachplan` | `stage/1-intake` | `stage/2-fachplan` |
| `ticket-techplan` | `stage/2-fachplan` | `stage/3-techplan` |
| `ticket-tasks` | `stage/3-techplan` | `stage/4-bereit` |
| `ticket-review` | `stage/4-bereit` | `stage/5-ready` (Freigabe) · `stage/4-nacharbeit` (Nacharbeit) |
| `ticket-implement` | `stage/5-ready` | `stage/6-in-arbeit` (Start) → `stage/7-unit` (fertig) |
| `ticket-unittest` | `stage/7-unit` | `stage/8-e2e` (grün) · `stage/5-ready` (rot) |
| `ticket-e2e` | `stage/8-e2e` | `stage/9-impl-review` (grün) · `stage/5-ready` (rot) |
| `ticket-implreview` | `stage/9-impl-review` | `stage/10-in-review` (zufrieden) · `stage/5-ready` (unzufrieden) |
| `ticket-pr` | `stage/10-in-review` | `stage/11-pr-offen` |

Aus `stage/4-nacharbeit` geht es nur weiter, wenn der Mensch das Label von Hand auf die Stufe
zurücksetzt, deren Schritt er wiederholen will (z. B. `stage/2-fachplan`, um den fachlichen Plan
nachzuschärfen). Danach greift die strikte Vorbedingung wieder.

## Aufbau des Ticket-Bodys

`ticket-pull` legt das Ticket mit dieser Struktur an. Spätere Schritte **ersetzen jeweils nur
ihren Abschnitt** (Platzhalter → Inhalt); die anderen Abschnitte bleiben unverändert.

```markdown
> *Von einem KI-Agenten im Workflow erstellt.*

**Upstream:** BoP-haeger/meme-generator-kata#<n> · **Prio:** <x>

## Fachlicher Plan

_(ausstehend — `/ticket-fachplan <nr>`)_

## Technischer Plan

_(ausstehend — `/ticket-techplan <nr>`)_

## Tasks

_(ausstehend — `/ticket-tasks <nr>`)_

## Review

_(ausstehend — `/ticket-review <nr>`)_
```

Die Zeile `**Upstream:** …#<n>` ist zugleich der **Dedup-Marker**: bevor `ticket-pull` ein
neues Ticket anlegt, prüft es, ob bereits ein Issue mit diesem Marker existiert.

## Teil 2: Implementierung

Teil 2 beginnt am freigegebenen Ticket (`stage/5-ready`) und führt es über Implementierung,
Unit- und E2E-Tests, Implementierungs-Review bis zum PR. Fünf diskrete, einzeln ausgelöste
Rollen (`ticket-implement`, `ticket-unittest`, `ticket-e2e`, `ticket-implreview`, `ticket-pr`),
jede mit strikter Label-Vorbedingung. Die Schleife (rote Tests / unzufriedener Review) läuft über
Labels zurück auf `stage/5-ready`.

### Worktree

- Der **erste** `ticket-implement`-Lauf legt den Arbeitsplatz an: `main` aktualisieren
  (`git checkout main && git pull --ff-only`), dann `git worktree add` in
  `../meme-generator-kata-fabi-worktrees/ticket-<nr>` mit neuem Branch `ticket-<nr>-<slug>`
  (slug aus dem Titel, z. B. `ticket-1-f3-lange-captions`).
- Branch und Worktree-Pfad werden im Body-Abschnitt `## Umsetzung` festgehalten.
- **Alle** Folge-Rollen (Tester, Reviewer, PR) arbeiten in genau diesem Worktree.
- Spätere `ticket-implement`-Läufe (Nacharbeit) erkennen den vorhandenen `## Umsetzung`-Eintrag
  und arbeiten im **bestehenden** Worktree weiter — **kein** erneutes main-Update, **kein** neuer
  Worktree.

### Der Abschnitt `## Umsetzung`

`ticket-implement` ergänzt den Body (nach `## Review`) einmalig um:

```markdown
## Umsetzung

**Branch:** `ticket-<nr>-<slug>`
**Worktree:** `../meme-generator-kata-fabi-worktrees/ticket-<nr>`

### Verlauf

- <Rolle>: <Ergebnis in einem Satz> (<Link zum Detail-Kommentar, falls vorhanden>)
```

Jede Teil-2-Rolle hängt **eine** Zeile an `### Verlauf` an. Das Verlauf-Log bleibt knapp.

### Detail-Kommentare

Ausführliche Befunde gehören als **Issue-Kommentar** ans Ticket (nicht in den Body):

- Tester bei **Rot**: welche Tests scheitern und warum (relevante Ausgabe, gekürzt).
- Impl-Reviewer bei **Unzufriedenheit**: konkrete, umsetzbare Mängel.

Jeder Kommentar beginnt mit dem Disclaimer. Die Verlauf-Zeile verweist auf den Kommentar.

### Tester-Grundregel

Unit- und E2E-Tester schreiben Tests **nach dem erwarteten Verhalten** (Akzeptanzkriterien aus dem
fachlichen Plan), **nicht** nach der vorhandenen Implementierung. Ein Test, der nur das abbildet,
was der Code zufällig tut, ist wertlos. Rote Tests → Handback an den Implementer, nicht Test
„anpassen, bis grün".

### Code-Qualitäts-Gates (Impl-Reviewer)

Verbindlich grün, sonst Handback: `uv run ruff check .`, `uv run ruff format --check .`,
`uv run pyright`. Zusätzlich: fachliche Abdeckung aller Akzeptanzkriterien und allgemeine
Best-Practice-Beurteilung.

## Konventionen

- **Sprache:** Ticket-Inhalte auf Deutsch (passend zu Upstream und `AGENTS.md`).
- **Reines Markdown**, keine HTML-Entities (`&lt;`, `&amp;` etc.) im Ticket.
- **Disclaimer:** Jeder vom Agenten erzeugte Body und jeder Kommentar beginnt mit
  `> *Von einem KI-Agenten im Workflow erstellt.*`
- **Kein Code in Teil 1.** Fachlicher und technischer Plan sind Pläne; die Umsetzung ist Teil 2.
- **Ein Schritt, ein Agent.** Jedes Schritt-Skill erledigt genau seine Stufe und hört dann auf.
- Die Domäne/Architektur steht in `AGENTS.md` (Abschnitt „Aufbau").
