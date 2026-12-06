# Civic figures: candidates for the gov2.ro dashboard (2026-12-07)

Input for the section "Din universul civic" of gov2.ro (package F of `gov2.ro/docs/briefs/2026-12-06-dashboard.md`; the collector is `prometeu/tools/build_pulse.py`).

## Method

- One Chrome load of each catalogue URL on 2026-12-07 (214 entries, 6 at a time). The hosts in `colectare-interzisa.csv` got no request (8 entries).
- Six Sonnet agents read the screenshots and the page text. They copied the headline figures as the pages show them and gave each entry a value from 0 to 3.
- **Not checked:** a machine-readable source. Every figure below comes from the visible page. Package F needs a documented JSON, CSV, API or MCP source for each figure. HTML scraping of a third party needs the owner's yes for each host.
- The verdict and the figures of each entry: `site-check-2026-12-07.csv` (beside this file). The verdict is the agent's reading; `intrari.csv` holds the decision.

## Already on the dashboard or already researched

- In `civic` now: leginoi, companii-de-stat, civia.
- Researched, waits for the owner (prometeu `docs/BACKLOG.md`): transparenta-eu, sondaje-romania, lipseste, monitor-safe, monitorul-ai, romania-transparenta, monitor-energie.
- gov2 projects with their own section: ins-gov2, posturi-gov2, org-gov2.

## Ranked candidates (new)

Order: the figure says something about the country today, the figure is not an INS+ duplicate, and the page hints at a data file.

| # | Entry | Figures seen (as on the page) | Why | Source hint |
|---|---|---|---|---|
| 1 | `dosarjust` (dosarjust.ro) | 5.457.136 dosare în arhivă (05.12.2026); 20.221 ședințe azi; 245 instanțe | Daily load of the courts; nothing like it on the page now | portal.just.ro; find the data call |
| 2 | `coada-registrul-comertului` (GitHub Pages) | 138 zile așteptare (model, interval 105–175); 902.243 cereri CAEN în așteptare | Performance of a state service, with a forecast | Reports and Python code; static files likely |
| 3 | `pagubiti` (GitHub Pages) | 888 valuri de procese identice; 91.498 dosare; 216 acțiuni colective (3 dec 2026) | Mass litigation against the state and firms | portal.just.ro; static files likely |
| 4 | `ce-cumpara-primaria` (Vercel) | 69,3 mld lei achiziții ale primăriilor (2025); 537.162 contracte; 3.184 primării | Local spending at a glance | SEAP; check for a JSON route |
| 5 | `semnal-razboiul-hibrid` (semnal.eu) | 203 incidente documentate din 2014; 29 în România; 92 atacuri lângă graniță în 2026 (MApN) | Security, rare as a number | Sources per incident; no file seen |
| 6 | `complet-online` (mariuscomper.uk) | 502 din 613 servicii „integral online” au doar „La ghișeu” (30 aug 2026) | A sharp conclusion about digital public services | No licence stated (same host as the budget JSON that waits for the owner) |
| 7 | `amscapat` | 66 cazuri; prejudiciu 1,6 mld; 35 prescrise (4 dec 2026) | Justice outcome in one line | No file seen |
| 8 | `monitor-cetatenie` (gregorieu.com) | 1 an 8 luni timp tipic; 55.156 cereri în 2024 (12.11.2026) | Performance of a state service | Yearly table on the page |
| 9 | `barometrul-digital` | media 7,09 din 10; 2.490 instituții (iulie 2026) | Digital state, by round | Catalogue and report pages |
| 10 | `imobile-rapps` | 197 din 806 imobile RA-APPS neocupate; 5.808.756 RON/lună chirii | State assets | "Export CSV" button |
| 11 | `despre-femicid` | 98 cazuri din ian. 2025 | Social indicator with no official count | "Date" page |
| 12 | `harta-vaccinarii` (romaniainteractiva.ro) | 0 din 42 județe la 95 % ROR; media 66,9 % (2026) | Public health; the source is INSP, not INS | No file seen |

Second row (good, but weaker or slower): `solomonar` (146.791 declarații de avere; `organizatii/_index.json`), `monitorul-ai-integritate` (2.850.990 declarații colectate), `politicieni-corupti` (406 condamnați din 823), `465` (226 din 465 parlamentari fără email public), `redirectioneaza` (71.923 formulare în 2026), `verifica-psiholog` (38.327 psihologi, 10.204 suspendați), `igov-analiza-presei` (142.944 articole în noiembrie; CSV export), `pe-datorie` (8,0 lei din 100 încasați merg la dobânzi, 2025), `harta-digitalizarii-primariilor` (scor mediu 4,57 din 10), `sondajele-romaniei` (a different site from `sondaje-romania`; the poll decision of the owner covers both).

## Leave out (duplicates of INS+ or stale)

- INS or Eurostat figures shown again: `parc-auto-judete`, `speranta-viata-judete`, `mortalitate-evitabila`, `universitatile-romaniei`, `pacienti-medic`, `unul-din-100`, `unde-se-termina-asfaltul`, `ultima-noapte-pib`, `constru-pentru-cine`, `trei-din-patru`, `ce-face-statul-cu-1000-de-lei`, `vichub-data`. Use one only when the comparison is the point.
- Firm counts (`registrul-firmelor`, `firmdex`, `lista-firme`): a total count of firms is not news. `registrul-firmelor` offers a free API (1.000 requests a day).
- `ro-alert` (lab.gov2.ro, a gov2 project): the data stops at 2026-08-31. Repair the collection before any figure goes on the home page.

## Next step

The owner wants a script that fetches new figures from all sites, and a dashboard on civtech.gov2.ro (backlog, 2026-12-07). This list is its first input.


A Sonnet brief, under the rules of package F: for candidates 1–8, find a machine-readable source (at most 6 requests for each host), record the recipe, the licence and CORS, and stop at a login, a key or a CAPTCHA.
