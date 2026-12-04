# Baby INA — scop, logică și limite

> **Stare la 2026-12-04: doar proiect.** Nimic nu este construit sau găzduit. Sursa tuturor faptelor de aici este specificația [`docs/specs/baby-ina.md`](../specs/baby-ina.md). Unde textul diferă de specificație, specificația are dreptate.

## 1. Scopul

Un asistent AI pune o întrebare, în română sau în engleză.
Baby INA întoarce intrările din catalog care pot răspunde, motivul fiecărei potriviri și calea către date.

Versiunea 1 face trei lucruri și nimic altceva:

1. Găsește intrările potrivite pentru o întrebare.
2. Descrie o intrare: seturile ei de date și variabilele ei.
3. Spune cum se ajunge la date (pagină, fișier, API sau server MCP) și dacă accesul automat este permis.

Baby INA nu răspunde la întrebare. Nu apelează niciun model AI și niciun alt serviciu.

## 2. Ce date folosește

Baby INA citește un singur fișier: indexul `ina/index.json`, generat de catalog la fiecare publicare.
O schimbare în catalog ajunge la server prin acest fișier. Serverul îl reîncarcă singur, la un interval fix.

Indexul conține doar fapte **acceptate** de editor:

| Ce | Condiția |
|---|---|
| Intrările (proiecte, organizații, resurse, publicații) | `clasificare_stare=acceptat`. O intrare `ascuns` nu apare niciodată. |
| Temele (subiecte, teme, scopuri, funcționalități, formate, tehnologii, instituții, acoperire) | Din vocabularul catalogului. |
| Furnizorii de date ai fiecărei intrări | Relații `date_din` și furnizori `acceptat`. |
| Fișele seturilor de date | `stare=acceptat`. |
| Variabilele (de exemplu CUI, județ, prezență la vot) | Grupuri `revizuit`, selectori `confirmat`. |
| Linkurile intrării | Linkurile cu rol (`api`, `mcp`, `date`) și adresa principală. |
| Sinonimele și întrebările-exemplu | Fișiere noi, `ina-alias.csv` și `intrebari.csv`, doar rândurile `acceptat`. |

Un rând `propus` nu ajunge niciodată în index.

Indexul mai conține câteva **observații generate** de scripturile catalogului, aceleași ca pe site: starea (activ, arhivat, offline), data de început, data ultimei actualizări, scorul de relevanță și cuvintele-cheie din inventarul site-ului unui proiect.
Niciun om nu le acceptă una câte una. Un rezultat le numește observații și dă data verificării.

## 3. Cele patru unelte

Toate uneltele doar citesc. Toate primesc `lang`: `ro` (implicit) sau `en`.

| Unealta | Ce face |
|---|---|
| `find_projects` | Caută intrări pentru o întrebare. Filtre opționale: temă, variabilă, furnizor, fel de acces, secțiune, doar intrări active. Implicit 5 rezultate, cel mult 20. |
| `get_project` | Dă o intrare completă: fișele, variabilele cu numele reale ale câmpurilor, rețeta de acces. |
| `get_variable` | Dă un grup de variabile și intrările care îl publică, cu numele câmpurilor. |
| `list_vocabulary` | Dă valorile valide pentru filtre: teme, variabile, furnizori, feluri de acces, județe. |

Fiecare răspuns are aceeași formă: o stare (`ok`, `no_match`, `error`), un mesaj scurt, datele, proveniența (versiunea indexului și licența), avertismentele și cel mult trei sugestii de pas următor.

## 4. Cum potrivește o întrebare cu o intrare

**Normalizarea.** Întrebarea și textul indexului trec prin aceeași regulă: litere mici, fără diacritice, fără punctuație, spații simple. Este regula căutării de pe site.

**Stratul 1: expresii revizuite.** Serverul caută în întrebare expresiile acceptate de editor: numele temelor și sinonimele lor, numele variabilelor, numele furnizorilor și întrebările-exemplu.
O expresie se potrivește doar ca întreg de cuvinte. O expresie lungă câștigă în fața unei expresii scurte pe care o conține.
O temă, o variabilă sau un furnizor găsit dă un bonus fiecărei intrări care îl are. O întrebare-exemplu găsită dă un bonus mai mare intrării ei.

**Stratul 2: BM25.** Este o metodă clasică de căutare în text, fără model AI. Fiecare intrare este un document cu câmpuri ponderate.
Ponderile de pornire: numele 3; descrierea scurtă, temele și întrebările-exemplu 2,5; furnizorii, variabilele și fișele 2; descrierea 1; cuvintele-cheie din inventar 0,5.
Cuvintele de legătură și cuvintele de întrebare („care”, „cât”, „unde”, „cum”, „ce” etc.) sunt ignorate.

**Ordinea.** Relevanța este scorul BM25 plus bonusurile. La egalitate: o intrare activă înaintea uneia arhivate sau offline, apoi scorul din catalog, apoi numele scurt (slug).

**Pragurile.** Sub un prag minim, răspunsul este `no_match`: catalogul nu are o intrare potrivită. O intrare mult mai slabă decât cea mai bună este scoasă din listă.

**Motivul.** Fiecare rezultat are câmpul `why`: temele, variabilele, furnizorii și întrebarea-exemplu potrivite, plus cele trei cuvinte cu cea mai mare greutate și câmpul în care apar.

Trei valori se măsoară la construcție, nu se fixează dinainte: tratarea formelor flexionare ale cuvintelor românești, ponderile și cele două praguri. Valorile alese intră în anexa B a specificației.

**Aceeași întrebare și același index dau mereu același rezultat.**

## 5. Locurile

Catalogul nu înregistrează ce județe sau ce localități acoperă un proiect.

- Serverul recunoaște în întrebare numele celor 42 de județe. Le scoate din căutarea în text și le raportează ca restricție **neverificată**.
- O intrare cu date la nivel de județ sau de localitate primește un bonus și marcajul `placeDetail`.
- Mesajul spune că acoperirea pe județe nu este verificată.

Versiunea 1 nu recunoaște numele de localități.

## 6. Rețeta de acces

Pentru fiecare intrare, rețeta enumeră căile cunoscute către date. Sursele, în ordine:

1. fișele acceptate ale seturilor de date (felul accesului și adresa);
2. linkurile intrării cu rolul `api`, `mcp` sau `date`;
3. adresa principală a intrării, ca pagină web.

Fiecare cale primește o valoare pentru accesul automat:

| Valoare | Când |
|---|---|
| `interzis` | Gazda este pe lista catalogului de gazde care interzic accesul automat. Rețeta dă motivul și data. Asistentul nu are voie să ceară adresa; îi dă omului linkul. |
| `permis` | O fișă acceptată declară un API deschis (fără cheie) sau un fișier, iar gazda nu este pe listă. |
| `necunoscut` | Orice alt caz. Pentru un API cu cheie, un avertisment spune că omul are nevoie de o cheie de la proiect. |

Felurile de acces sunt codurile listei `acces_set` din `valori.csv` (`web`, `fisier`, `api`, `api-cheie`, `la-cerere`), plus `mcp`.
O cale `la-cerere` (datele se dau la cerere, de exemplu pe Legea 544/2001) este `interzis` pe o gazdă din listă și `necunoscut` în rest. Adresa ei poate lipsi. Mesajul spune că omul trebuie să ceară datele de la proiect.

Baby INA nu testează nicio adresă. Rețeta spune ce a înregistrat catalogul și când.

## 7. Ce refuză și ce semnalează

| Situația | Răspunsul |
|---|---|
| Nicio intrare peste prag | `no_match`. Asistentul spune că nu există un proiect și nu inventează unul. |
| O întrebare largă (multe potriviri, cel mult două cuvinte cu sens, de exemplu „buget”) | `ok`, cu avertismentul `broad_question` și cu cele mai frecvente teme ca filtre gata de folosit. |
| Argumente greșite sau prea mari (o întrebare de peste 500 de caractere) | `error` / `invalid_input`. |
| O intrare necunoscută sau ascunsă | `error` / `unknown_slug`. Mesajul este același pentru ambele. |
| Un grup de variabile necunoscut | `error` / `unknown_variable`. |
| Prea multe cereri | `error` / `busy`. |
| Un răspuns prea mare (peste 32 KiB) | Serverul scurtează întâi descrierile, apoi refuză cu `response_budget`. |

## 8. Jurnalul cererilor

- Fiecare cerere scrie un rând tehnic: unealta, starea, durata, mărimea răspunsului.
- Pe serverul public, jurnalul complet este pornit. Pentru fiecare cerere acceptată, el păstrează: momentul, unealta, starea, argumentele (deci textul întrebării) și lista intrărilor din răspuns.
- Jurnalul **nu** păstrează adresa IP, antetele cererii sau numele aplicației. Pentru o cerere respinsă ca invalidă sau din cauza aglomerării, păstrează doar mărimea și o amprentă (SHA-256) a argumentelor, nu textul.
- Furnizorul de găzduire poate păstra, un timp limitat, date despre conexiune.
- Un om citește jurnalul pentru a găsi sinonime și întrebări-exemplu noi. Niciun script nu mută o întrebare din jurnal în catalog.
- Fișierul jurnalului nu se publică și nu intră în repository. O întrebare din jurnal devine publică doar ca rând în `intrebari.csv`, scris de un om și acceptat de proprietarul catalogului. ⟦O6 — publicarea jurnalului, nedecisă; recomandarea este „nu”⟧

## 9. Limitele cunoscute

- **Puține sinonime.** Oamenii spun „abandon școlar”; catalogul spune `invatamant`. Calitatea depinde de sinonimele și de întrebările-exemplu pe care editorul le acceptă.
- **Fără acoperire pe județe și pe localități** (secțiunea 5).
- **Puține căi de acces înregistrate.** Unele proiecte au un API pe care catalogul nu l-a marcat încă.
- **Un set de test mic.** Setul are 51 de întrebări, scrise de autorul specificației. Cifrele lui sunt o bază de comparație, nu o dovadă de calitate pentru întrebări reale.

## 10. Ce nu intră în versiunea 1

- **Răspunsuri directe.** O versiune ulterioară poate cere date de la un proiect care oferă un API sau un server MCP, și poate întoarce valoarea cu sursa ei. Condiții: proiectul este de acord, conexiunea este declarată în datele catalogului, verificarea gazdelor interzise rulează înainte de fiecare cerere, iar serverul nu păstrează cheia altcuiva. Este un plan, nu o promisiune.
- **Localitățile**, prin proiectul înrudit `ciulei` (versiunea 2).
- **Un API JSON static cu fișier OpenAPI.**
- **Căutarea cu embeddings.** Respinsă: un model la rulare costă și dă rezultate greu de testat.
- **O pagină de chat.** Baby INA este pentru asistenți. Site-ul își păstrează căutarea.

## Deciziile deschise

- Adresa publică: ⟦O1 — adresa publică, nedecisă⟧.
- Fraza de licență din răspunsuri: ⟦O2 — fraza de licență, nedecisă⟧.
- Publicarea jurnalului: ⟦O6 — nedecisă; recomandarea este „nu”⟧.
