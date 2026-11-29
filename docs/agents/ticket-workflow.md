# Ticket-Workflow (Teil 1: Ticket vorbereiten)

Gemeinsame Konfiguration für die Schritt-Skills `ticket-pull`, `ticket-fachplan`,
`ticket-techplan`, `ticket-tasks`, `ticket-review`. Jedes Skill liest diese Datei zuerst.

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

Stufenwechsel = altes `stage/*`-Label entfernen, neues setzen:

```sh
gh issue edit <nr> --remove-label "stage/1-intake" --add-label "stage/2-fachplan"
```

Prio-Labels: `prio/1`–`prio/4`.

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

## Konventionen

- **Sprache:** Ticket-Inhalte auf Deutsch (passend zu Upstream und `AGENTS.md`).
- **Reines Markdown**, keine HTML-Entities (`&lt;`, `&amp;` etc.) im Ticket.
- **Disclaimer:** Jeder vom Agenten erzeugte Body und jeder Kommentar beginnt mit
  `> *Von einem KI-Agenten im Workflow erstellt.*`
- **Kein Code in Teil 1.** Fachlicher und technischer Plan sind Pläne; die Umsetzung ist Teil 2.
- **Ein Schritt, ein Agent.** Jedes Schritt-Skill erledigt genau seine Stufe und hört dann auf.
- Die Domäne/Architektur steht in `AGENTS.md` (Abschnitt „Aufbau").
