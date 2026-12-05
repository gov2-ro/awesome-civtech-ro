"""The messages of Baby INA, in Romanian and English (spec 6.1). Standard library only.

`t(lang, key, **values)` returns the text of `key` in `lang` with `values` filled in. Both languages hold the same keys (a test checks this).
An unknown language gives Romanian. An unknown key raises `KeyError`. Ids, slugs and URLs are values: they are never translated.
Style: simplified technical English; short sentences.
"""

RO = {
    # input errors
    "invalid.unknown_tool": "Unealta „{tool}” nu există. Unelte disponibile: {tools}.",
    "invalid.not_object": "Argumentele trebuie să fie un obiect JSON.",
    "invalid.not_json": "Argumentele trebuie să fie JSON simplu.",
    "invalid.too_big": "Argumentele au {size} octeți. Limita este {max} octeți.",
    "invalid.missing": "Lipsește argumentul „{name}”.",
    "invalid.unknown_argument": "Argumentul „{name}” nu există.",
    "invalid.type": "Argumentul „{name}” trebuie să fie de tipul {type}.",
    "invalid.enum": "Argumentul „{name}” trebuie să fie una dintre valorile: {values}.",
    "invalid.range": "Argumentul „{name}” trebuie să fie între {min} și {max}.",
    "invalid.too_long": "Argumentul „{name}” are mai mult de {max} de caractere.",
    "invalid.need_question_or_filter": "Trimite o întrebare sau cel puțin un filtru.",
    "invalid.unknown_filter": "Valoarea filtrului „{name}” nu există în catalog.",
    # refusals
    "error.unknown_slug": "Nu există o intrare cu acest cod în catalog.",
    "error.unknown_variable": "Nu există un grup de variabile cu acest cod.",
    "error.response_budget": "Rezultatul are {size} octeți. Limita este {max} octeți.",
    "error.index_stale": "Baby INA nu poate verifica acum indexul catalogului. Nu dă niciun rezultat, pentru că indexul poate fi depășit.",
    "error.busy": "Serverul primește prea multe cereri. Încearcă din nou peste un minut.",
    # find_projects
    "find.ok": "Am găsit {total} intrări potrivite; arăt {shown}.",
    "find.no_match": "Căutarea nu a găsit o intrare sigură pentru această cerere.",
    "find.no_match_filters": "Nicio intrare nu respectă filtrele.",
    "find.place_note": "Catalogul nu înregistrează ce județe acoperă o intrare; județul din întrebare nu este verificat.",
    # get_project, get_variable, list_vocabulary
    "project.ok": "{name} ({kind}), stare {status}. Pagina din catalog: {page}",
    "variable.ok": "Grupul „{label}”: {count} intrări îl publică.",
    "vocabulary.ok": "{count} valori pentru „{kind}”.",
    "vocabulary.counties": "{count} județe. Catalogul nu verifică ce județe acoperă o intrare.",
    # warnings
    "warning.broad_question": "Întrebarea este largă: {total} intrări se potrivesc. Restrânge cu un filtru din `refine`.",
    "warning.not_live": "Starea nu este activă pentru: {slugs}. Nu prezenta intrarea ca un serviciu care funcționează.",
    "warning.forbidden": "Gazda {host} interzice accesul automat ({reason}). Nu cere adresa cu o unealtă; dă persoanei adresa paginii: {page}",
    "warning.key_required": "Accesul prin API cere o cheie. Persoana trebuie să ceară cheia de la proiect.",
    "warning.on_request": "Datele se dau la cerere. Persoana trebuie să ceară proiectului.",
    "warning.shortened": "Rezultatul a fost scurtat: descrierile lungi sunt tăiate.",
    # recovery
    "recovery.shorter_arguments": "Trimite argumente mai scurte.",
    "recovery.describe_data": "Descrie datele sau acțiunea dorită, nu doar locul.",
    "recovery.list_topics": "Vezi subiectele valide pentru filtru.",
    "recovery.list_providers": "Vezi furnizorii valizi pentru filtru.",
    "recovery.list_variables": "Vezi grupurile de variabile valide.",
    "recovery.find_by_name": "Caută intrarea după nume.",
    "recovery.refine_topic": "Restrânge la subiectul „{label}” ({count} intrări).",
    "recovery.narrow_budget": "Cere mai puține rezultate sau adaugă un filtru.",
    "recovery.retry_later": "Trimite aceeași cerere peste un minut.",
    "recovery.retry_index": "Trimite aceeași cerere mai târziu.",
}

EN = {
    "invalid.unknown_tool": "The tool \"{tool}\" does not exist. Available tools: {tools}.",
    "invalid.not_object": "The arguments must be a JSON object.",
    "invalid.not_json": "The arguments must be plain JSON.",
    "invalid.too_big": "The arguments are {size} bytes. The limit is {max} bytes.",
    "invalid.missing": "The argument \"{name}\" is missing.",
    "invalid.unknown_argument": "The argument \"{name}\" does not exist.",
    "invalid.type": "The argument \"{name}\" must be of type {type}.",
    "invalid.enum": "The argument \"{name}\" must be one of: {values}.",
    "invalid.range": "The argument \"{name}\" must be between {min} and {max}.",
    "invalid.too_long": "The argument \"{name}\" is longer than {max} characters.",
    "invalid.need_question_or_filter": "Send a question or at least one filter.",
    "invalid.unknown_filter": "The value of the filter \"{name}\" is not in the catalogue.",
    "error.unknown_slug": "The catalogue has no entry with this slug.",
    "error.unknown_variable": "There is no variable group with this id.",
    "error.response_budget": "The result is {size} bytes. The limit is {max} bytes.",
    "error.index_stale": "Baby INA cannot check the catalogue index now. It gives no result, because the index can be out of date.",
    "error.busy": "The server gets too many requests. Try again in one minute.",
    "find.ok": "Found {total} matching entries; showing {shown}.",
    "find.no_match": "The search found no reliable entry for this request.",
    "find.no_match_filters": "No entry matches the filters.",
    "find.place_note": "The catalogue does not record which counties an entry covers; the county in the question is not verified.",
    "project.ok": "{name} ({kind}), status {status}. Catalogue page: {page}",
    "variable.ok": "The group \"{label}\": {count} entries publish it.",
    "vocabulary.ok": "{count} values for \"{kind}\".",
    "vocabulary.counties": "{count} counties. The catalogue does not verify which counties an entry covers.",
    "warning.broad_question": "The question is broad: {total} entries match. Narrow it with a filter from `refine`.",
    "warning.not_live": "The status is not live for: {slugs}. Do not present the entry as a working service.",
    "warning.forbidden": "The host {host} forbids automated access ({reason}). Do not request the address with a tool; give the person the page address: {page}",
    "warning.key_required": "The API needs a key. The person must ask the project for the key.",
    "warning.on_request": "The data is given on request. The person must ask the project.",
    "warning.shortened": "The result was shortened: long descriptions are cut.",
    "recovery.shorter_arguments": "Send shorter arguments.",
    "recovery.describe_data": "Describe the data or the action that you need, not only the place.",
    "recovery.list_topics": "See the valid topics for the filter.",
    "recovery.list_providers": "See the valid providers for the filter.",
    "recovery.list_variables": "See the valid variable groups.",
    "recovery.find_by_name": "Search for the entry by name.",
    "recovery.refine_topic": "Narrow to the topic \"{label}\" ({count} entries).",
    "recovery.narrow_budget": "Ask for fewer results or add a filter.",
    "recovery.retry_later": "Send the same request again in one minute.",
    "recovery.retry_index": "Send the same request again later.",
}

CATALOGUES = {"ro": RO, "en": EN}


def t(lang: str, key: str, **values) -> str:
    """The message `key` in `lang` (`ro` or `en`; anything else gives `ro`), with `values` filled in."""
    return CATALOGUES.get(lang, RO)[key].format(**values)
