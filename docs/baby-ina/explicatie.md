# Baby INA — ce este, pe scurt

> **Stare la 2026-12-05: perioadă de test (alpha).** Versiunea 1 rulează de la 2026-12-05 la `https://api-civtech.gov2.ro/mcp`. Nu cere cheie și nu cere cont.
> Nu promitem că serviciul este mereu disponibil. Sursa faptelor este specificația [`docs/specs/baby-ina.md`](../specs/baby-ina.md).

## Ce este

Baby INA este un mic serviciu pentru asistenții AI (ChatGPT, Claude și alții).
Un asistent îi pune o întrebare. Baby INA răspunde cu proiectele din catalogul [CivTech România](https://civtech.gov2.ro/) care pot răspunde la acea întrebare.

Pentru fiecare proiect găsit, Baby INA spune:

- **de ce** l-a ales (ce cuvinte, ce temă sau ce sursă de date se potrivește);
- **unde** sunt datele: pagina proiectului, un fișier, un API sau un server MCP;
- **dacă** un program are voie să le citească automat.

Tehnic, Baby INA este un server [MCP](https://modelcontextprotocol.io/) (Model Context Protocol): un fel standard prin care un asistent AI folosește o unealtă.

Numele este o glumă despre ION, „consilierul onorific” al Guvernului din 2023.

## Ce face

Întrebarea: *„Care este promovabilitatea la bacalaureat în județul Vaslui?”*

Baby INA nu știe cifra. Știe ce proiecte din catalog publică rezultatele la bacalaureat. Le numește, spune de ce le-a ales și dă adresa paginii.
Asistentul merge apoi la proiect și răspunde de acolo, cu sursa.

Alte exemple de întrebări pentru care Baby INA caută proiecte:

- Ce firme au câștigat contracte cu primăria din orașul meu?
- Unde găsesc declarațiile de avere ale demnitarilor?
- Ce risc seismic are localitatea mea?
- Cum fac o cerere de informații publice pe Legea 544?
- Există un API cu date statistice de la INS?
- Who won public procurement contracts in Romania? (merge și în engleză)

Exemplele vin din lista de test a proiectului. Proprietarul catalogului a acceptat-o ca punct de plecare, fără o revizuire a fiecărei întrebări.

## Ce nu face

- **Nu răspunde el la întrebare.** Numește proiectele care pot răspunde.
- **Nu inventează.** Când nu are destule dovezi pentru o cale sigură, spune „nu am găsit” (de exemplu la *„Care este prognoza meteo pentru mâine în Brașov?”*).
- **Nu folosește un model AI.** Aceeași întrebare dă de fiecare dată același rezultat.
- **Nu vizitează site-urile proiectelor.** Versiunea 1 nu cere nimic de la un proiect. Folosește doar ce a verificat deja catalogul.
- **Nu ocolește interdicțiile.** Unele site-uri cer să nu fie citite automat. Baby INA le marchează `interzis` și îi spune asistentului să dea omului doar adresa.
- **Nu vorbește în numele proiectelor** și nici în numele vreunei instituții. Catalogul este un proiect independent.
- **Nu știe ce județe acoperă un proiect.** Catalogul nu ține această informație. Când întrebarea numește un județ, Baby INA spune că nu a putut verifica.

## Ce se înregistrează

Pe serverul public, Baby INA înregistrează fiecare cerere acceptată: momentul, unealta, starea, argumentele (deci textul întrebării) și lista proiectelor date ca răspuns.
Scopul este îmbunătățirea catalogului. Înregistrarea nu conține adresa IP și nici numele aplicației care întreabă.
Furnizorul de găzduire poate păstra, un timp limitat, date despre conexiune.
Jurnalul nu se publică.
**Nu trimite date personale sau confidențiale în întrebări.**

## Cum îl conectezi

Adresa serverului este `https://api-civtech.gov2.ro/mcp`. Este un server MCP la distanță (Streamable HTTP), fără cheie și fără cont.
Într-un asistent AI care acceptă MCP (de exemplu Claude sau ChatGPT, în funcție de versiune și de abonament), adaugi adresa ca „conector personalizat” sau ca server MCP la distanță. Pașii exacți diferă de la un asistent la altul. Consultă documentația asistentului tău.

Poți verifica serverul și fără asistent, cu un apel JSON-RPC. Comanda cere lista celor patru unelte:

```sh
U=https://api-civtech.gov2.ro/mcp
H='Content-Type: application/json'; A='Accept: application/json, text/event-stream'
curl -s -H "$H" -H "$A" -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' $U
```

Limite: 60 de apeluri pe minut pentru fiecare client și 600 pe minut în total. O cerere poate avea cel mult 65.536 de octeți.

## Mai departe

- Cum alege proiectele și ce limite are: [`cum-functioneaza.md`](cum-functioneaza.md).
- Nota pentru autorii proiectelor (în engleză): [`note-for-authors.md`](note-for-authors.md).
- Adresa publică: `https://api-civtech.gov2.ro/mcp` (perioadă de test).
- Licența: datele catalogului se pot refolosi conform EUPL v1.2. Fiecare răspuns poartă fraza „Source: CivTech România (civtech.gov2.ro), EUPL-1.2.”
