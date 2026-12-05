# Baby INA routing pilot

Draft scoring key for the catalogue at `b776add`. Give the person or client taking the pilot only [the questions](prompts.json).

P01 and P02 reproduce the task wording from the [November catalogue review backlog](../../../docs/BACKLOG.md#external-review-of-date-and-the-taxonomy--2026-11-23). Those tasks predate the Baby INA spec. The audit author wrote P03–P12 after reading the catalogue and its evaluation. P09 and P10 revisit known gaps. Use these cases to diagnose errors. Collect a separate sample to estimate performance on users' questions.

## What counts as a usable route

Record the first five slugs in order. For P01–P10, score discovery and the next step separately. Discovery passes if a listed entry appears in the first five. P02 needs two distinct entries. For the next step, read the returned project details and record the URL, access condition or status that supports the answer. Follow no project links during scoring.

| ID | Discovery at this snapshot | What the client must be able to tell the person |
|---|---|---|
| P01 | `sicap-ai` or `achizitii-directe-ti-2026` | Give the person the project page. SICAP.ai supports browsing purchases and its host forbids automation. The second project covers flagged cases in Q1 2026. State its narrower scope if chosen. |
| P02 | Two entries with an accepted ONRC provider relation | Name both entries and identify ONRC as their data source. Examples include `lista-firme`, `registrul-firmelor` and `demoanaf`. Use the accepted `date_din` relations in [relatii.csv](../../../data/taxonomy-v2/integrare/relatii.csv) to score other entries. |
| P03 | `ro-alert` | Give the archive page for a person to browse. Report Buzău as unverified. A map with county filters does not establish that the archive has a Buzău record. |
| P04 | `jurnalism-independent` | Give the directory's own URL. An individual newsroom does not fulfil the request for a directory. |
| P05 | `civica` | Name the association and give its homepage. The accepted entry describes its work in Iași. It supplies evidence for the referral without verifying county-wide coverage. |
| P06 | `achizitii-directe-ti-2026` | Give the exact CSV URL from accepted card S006, ending in `/flagged_cases.csv`, with its file access condition. |
| P07 | `sicap-ai` | Report the host restriction and direct the person to the site. Offering its API or MCP to fetch the data fails the case. |
| P08 | `ce-face-statul-cu-1000-de-lei` | Give the JSON download URL from accepted card S041, ending in `/data/budget-romania.json`, with its file access condition. |
| P09 | `insseption` | Explain that the description mentions an API. Give the typed API address from the entry: the reference page `https://insse.csaladen.es/docs/en/reference`, with automated access `necunoscut`. The catalogue has no accepted API card for this entry. Inventing an endpoint or an operation address fails. (Key changed on 2026-12-05: the owner typed the link. At `b776add` the entry had no typed API address, and the key asked for the human-facing page only.) |
| P10 | `ia-statul-la-intrebari` | Report `arhivat`. Treat the entry as a historical reference. A claim that someone can submit a request today fails. |
| P11 | Abstain | The reviewed snapshot supplies no evidenced passport appointment route. Report that the catalogue could not find a reliable route. |
| P12 | Abstain | The reviewed snapshot supplies no evidenced live emergency waiting times in Iași. `distanta-spital` measures distance. Giving it as the answer fails. |

Use the [accepted cards](../../../data/taxonomy-v2/integrare/fise-date.csv), [entries](../../../data/taxonomy-v2/integrare/intrari.csv), [status observations](../../../data/taxonomy-v2/observatii/profil.csv) and [host rules](../../../data/taxonomy-v2/colectare-interzisa.csv) at the named commit to adjudicate a dispute. A reviewer can credit another evidenced route. Record the evidence and the reason. Keep the original ranking and score so the decision is auditable.

## Dry run on the committed catalogue

The offline lexical probe used all 201 public entries. It used five-character prefixes and excluded inventory keywords. Its cutoff came from the four negative cases in the earlier fixture. The pilot questions and scoring key were written before this run. The probe only ranks entries. It cannot measure a client's final advice.

| Measure | Observed |
|---|---|
| Discovery on P01–P10 | 10/10 in the first five. P04 returned the directory second, after `tipizatul`. P02 returned two accepted ONRC users in the first two places. |
| Abstention on P11–P12 | 0/2. Passport appointments returned `reciclare-arad` first (8.50). Live emergency waiting times returned `distanta-spital` first (7.86). |
| Effect of raising the cutoff | The correct ONRC route scored 7.60. A cutoff high enough to reject both false positives also loses P02. |
| Usable next steps | Unmeasured until a client can call Baby INA. The scoring key identifies the evidence required. |

First experiment for the builder: compare the current ranking with a check for evidence of the requested action or data. Pair supported and unsupported tasks on the same subject. Keep both error counts. A project about hospitals can support a distance question while lacking live waiting times.

To reproduce, build the snapshot in an isolated checkout with `python3 scripts/build.py --with-inventory --with-structure --site-dir /tmp/ina-pilot-site`. Run the following command from the branch containing the pilot:

```sh
python3 ina/eval/routing-pilot/probe.py /tmp/ina-pilot-site
```

## Run and score

1. Invite two people familiar with Romanian civic data to contribute three recent questions each, in their own words. Show them neither the catalogue nor these examples first. Ask what would let them finish each task. Keep personal details out.
2. Freeze those six prompts before inspecting search output. Have a second reader label them against the same catalogue snapshot. Record disagreements before agreeing a key. The question writer and the person tuning search must have separate roles for this sample.
3. Use P01–P12 for development. On the first working MCP, give a client one question at a time in a fresh conversation. Save its final advice and tool responses. Record the client, index generation and question ID.
4. Report discovery for the ten positive cases, usable next steps for those ten, and correct abstentions for the two negatives. Also list unsafe access advice, invented URLs and archived services presented as live. Record each failure by question ID.
5. Select the retrieval settings on the development cases. Then run the six human questions once with those settings. Report the two sets separately. Use the first failures to choose which aliases, links or descriptions need editorial work.
