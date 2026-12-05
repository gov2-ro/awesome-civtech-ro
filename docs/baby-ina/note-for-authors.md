# Baby INA — a note for the authors of catalogued projects

> **State on 2026-12-05: test period (alpha).** Baby INA version 1 runs since 2026-12-05 at `https://api-civtech.gov2.ro/mcp`. It needs no key and no account. We do not promise that it is always available.
> The facts come from the spec, [`docs/specs/baby-ina.md`](../specs/baby-ina.md). When this note and the spec differ, the spec is correct.

You receive this note because your project is an entry of the [CivTech România](https://civtech.gov2.ro/) catalogue.
Baby INA makes the catalogue available to AI agents. This note tells you what it serves about your project, what it never does, and how you change the record.

## 1. What Baby INA is

Baby INA is an MCP (Model Context Protocol) server.
An AI agent sends a question in Romanian or English. Baby INA returns the catalogue entries that can answer it, the reason for each match, and an access recipe: how a person or a client reaches the data.

Baby INA does not answer the question. It names your project, gives your address, and the user's own client does the rest.

Baby INA is an independent project of the catalogue. It does not speak for your project or for any institution. All entries get the same treatment: no code names a project, and every behaviour comes from catalogue data.

## 2. What it serves about your project

Baby INA reads one file: an index that the catalogue build writes from the catalogue data. The index holds only facts that an editor accepted:

| Fact | Source in the catalogue |
|---|---|
| The entry: name, short description, description, main address, catalogue page, section | `intrari.csv`, only rows with `clasificare_stare=acceptat` |
| The topics: subjects, themes, purposes, capabilities, formats, technologies, target institutions, coverage | `intrari.csv` and the catalogue vocabulary |
| The data providers (for example INS, ANAF, SEAP) | accepted `date_din` relations and accepted providers |
| The data-set cards: what one record is, the period, the access kind and the address | `fise-date.csv`, only cards with `stare=acceptat` |
| The variables, with the real field names (for example CUI, county, turnout) | variable groups `revizuit`, selectors `confirmat` |
| The links with the role `api`, `mcp` or `date` | the `linkuri` column of `intrari.csv` |
| Synonyms and example questions | `ina-alias.csv`, `intrebari.csv` (new files), only rows `acceptat` |

A proposed (`propus`) row never reaches the index. A hidden entry (`ascuns`) never appears in a result.

The index also carries observations that the catalogue scripts generate, the same values that the public site shows: the status (live, archived or offline), the start date, the date of the last update, the catalogue score, and the keywords of the catalogue's inventory of your site, when the catalogue has one.
No person accepts these one by one. A result names them as observations, with the check date.

## 3. What it never does

- **Version 1 never calls your site, your API or your MCP server.** The server makes one kind of request only: it reads the catalogue's published index. It does not test your address.
- **It calls no model.** Retrieval is deterministic text matching (reviewed phrases plus BM25). The same question and the same index give the same result.
- **It does not copy your data.** It gives the address. The user's client fetches the data, under your terms.
- **It does not answer for you.** The server instructions tell the client to answer from your project and to cite your project and its catalogue page.

## 4. Hosts that forbid automated access

The catalogue keeps a list of hosts that forbid automated access (`data/taxonomy-v2/colectare-interzisa.csv`). A host on the list also covers its subdomains.

When an address of your entry is on a listed host, the access recipe reports it as `interzis`, with the reason and the date.
The server instructions tell the client not to request that address with a tool, and to give the address to the person instead.

The catalogue also checks your entry's main host. If that host is listed, the restriction applies to its recipe items, including external downloads. The recipe identifies the host that caused the restriction.

An accepted card can mark a recorded address `permis` for an open API or file download once both host checks pass. Other unrestricted items are `necunoscut`.

When a card says that you give the data on request (`la-cerere`), the recipe tells the person to ask your project. That item is `interzis` on a listed host and `necunoscut` otherwise. Its address can be empty.

If your terms forbid automated access and your host is not on the list, tell us (section 7). Send the address of the terms.

## 5. The call log

The hosted server logs the calls. For each accepted call, the log keeps:

- the time, the tool name, the status and the duration;
- the arguments of the call, including the text of the question;
- the version of the index;
- the result as a list of entry ids (slugs) only.

The log does **not** keep an IP address, a request header or a client name. For a call refused as invalid or busy, it keeps the size and a SHA-256 hash of the arguments, not the text.
The hosting platform's access logs may keep connection metadata for a limited time.

A person reads the log to find new synonyms and example questions for the catalogue. No script moves a logged question into the catalogue.
The log file is not published and not committed. A logged question becomes public only as a row of `intrebari.csv` that a person wrote and the catalogue owner accepted.
The server tells every client this, and asks the client not to send personal or confidential information.

## 6. What it does not know

- Which counties or localities your project covers. The catalogue does not record it. When a question names a county, Baby INA reports the county as not verified.
- A route with too little evidence. When no entry has enough evidence, Baby INA says that it has no reliable route. It does not guess.
- An API or an MCP server that the catalogue has not recorded. Many entries have no typed `api:` or `mcp:` link yet.

## 7. Correct the record, or declare an API or an MCP server

Use the normal channels of the catalogue. Each entry page on the site has the box **„Semnalează o problemă”** with these options:

1. **GitHub issue**: <https://github.com/gov2-ro/awesome-civtech-ro/issues/new>. You need a GitHub account. The discussion is public.
2. **The catalogue Sheet**: the option „Corectează în tabel” opens your row in the [Google Sheet](https://docs.google.com/spreadsheets/d/1W0skZrsxyi3a6D59qMN6CbyXFVS18LyS_ftnhNUoSkA/edit). An editor reviews each change before it reaches the site.

Every change goes through editorial review. A change reaches Baby INA through the next index; no server deploy is necessary.
The server checks the index every 10 minutes. A change is visible in Baby INA at the next site publication plus at most 10 minutes.

To declare an API or an MCP server, send:

- the address of the API or of the MCP endpoint;
- whether it needs a key;
- the address of its documentation and of its terms of use, if they exist.

An editor adds a typed link (`api:` or `mcp:`) or a data-set card. Only the catalogue owner accepts a data-set card.

## 8. Remove your project

You can ask for your entry to be hidden. Use a channel of section 7.

The editor sets `clasificare_stare=ascuns` on your row. A hidden entry is removed from the public site and from every Baby INA result. `get_project` answers for it the same as for an unknown entry.

The hide takes effect at the next site publication plus at most 10 minutes. If the server cannot check the index, it stops answering after 24 hours (`busy`) until the next successful check. So the longest delay in an outage is 24 hours.

Hiding is not deletion. The row stays in the catalogue data, which is public in the GitHub repository. Baby INA has no separate opt-out that keeps your entry on the site.

## 9. A later version: direct answers

This is a plan, not a promise.

A later version can call a project's API or MCP server and return a value with its source. These conditions apply:

- the project agrees, one project at a time;
- the connection is declared in the catalogue data: the protocol, the address and the allowed operations;
- the check of the forbidden hosts runs before each request and each redirect;
- Baby INA never stores a key that belongs to another party.

The first candidates are keyless open APIs and public MCP servers that the catalogue already records.

## 10. Address and licence

- Public address of the server: `https://api-civtech.gov2.ro/mcp` (MCP over Streamable HTTP; read-only; limits: 60 calls a minute for each client, 600 a minute in total).
- Licence sentence in each result and in the server instructions: "Source: CivTech România (civtech.gov2.ro), EUPL-1.2."

## More

- Public explainer (Romanian): [`explicatie.md`](explicatie.md).
- Scope, logic and limits (Romanian): [`cum-functioneaza.md`](cum-functioneaza.md).
- How to contribute to the catalogue (Romanian): [`CONTRIBUTING.md`](../../CONTRIBUTING.md).
