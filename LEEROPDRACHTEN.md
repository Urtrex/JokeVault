# Leeropdrachten voor JokeVault

Dit bestand is een werkboek. Je leert de code kennen door te lezen, te voorspellen, één kleine wijziging te maken en daarna te controleren wat er gebeurt.

## Zo werk je

1. Lees eerst het stukje code dat bij de opdracht hoort.
2. Voorspel wat er gebeurt als je iets verandert.
3. Maak precies één kleine wijziging.
4. Test in de browser of met een commando.
5. Noteer wat je zag en maak daarna een Git-commit.

Doe één opdracht per keer. Iets stukmaken hoort erbij; dat is vaak de beste manier om te leren.

## Voorbereiding

Start de app:

```powershell
.venv\Scripts\python.exe app.py
```

Open daarna http://127.0.0.1:5000.

Maak een aparte Git-branch voor je oefeningen:

```powershell
git switch -c leren
git status
```

Maak eventueel onderaan dit bestand je eigen leerlog bij.

---

## Opdracht 1 - `config.py`: één bron van waarheid

**Lees:** `JOKEAPI_CATEGORIES`, `CATEGORY_LABELS` en `ALL_CATEGORIES`.

**Vragen:**

- Welke categorieën worden aan de externe JokeAPI doorgegeven?
- Waarom staat `dad-jokes` wel in `CATEGORY_LABELS` maar niet in `JOKEAPI_CATEGORIES`?
- Wat gebeurt er met de volgorde van de categorie-pills in de UI?

**Doe:**
Verander het label `"Dad jokes"` in `"Papgrappen"`. Herlaad de pagina.

**Controle:**
De categorie-pill en de favorietenfilter tonen nu "Papgrappen".

**Extra:**
Verplaats een categorie in `CATEGORY_LABELS` en kijk of de volgorde in de UI verandert.

**Klaar als:** je kunt uitleggen waarom één wijziging in `config.py` meteen op meerdere plekken zichtbaar is.

---

## Opdracht 2 - `app.py`: routes en JSON

**Lees:** de routes `/api/joke`, `/api/search` en `/api/favorites`.

**Doe:**
Bekijk de JSON die de app teruggeeft:

```powershell
Invoke-RestMethod "http://127.0.0.1:5000/api/favorites"
Invoke-RestMethod "http://127.0.0.1:5000/api/joke?category=programming"
Invoke-RestMethod "http://127.0.0.1:5000/api/search?keyword=computer&source=jokeapi"
```

**Opdracht:**
Voeg een eenvoudige route toe:

```python
@app.get("/api/health")
def api_health():
    return jsonify({"status": "ok"})
```

Test met:

```powershell
Invoke-RestMethod "http://127.0.0.1:5000/api/health"
```

**Klaar als:** je begrijpt dat een route inkomend verzoek → functie → JSON-antwoord is.

---

## Opdracht 3 - `services/jokes_api.py`: van API naar jouw formaat

**Lees:** `_normalise_dad_joke`, `_normalise_jokeapi_joke` en `get_new_joke`.

**Vragen:**

- Waarom heeft een dad-joke geen punchline?
- Wat betekent `type: "single"` en `type: "twopart"`?
- Waar wordt een grap opnieuw geprobeerd als hij al gezien is?

**Doe:**
Voeg in `category_jokeapi_jokes`, vlak na het normaliseren, een logregel toe:

```python
logging.info("Genormaliseerde grap, type: %s", joke["type"])
```

**Controle:**
Vraag een grap op en open daarna `app.log`. Zoek je nieuwe regel.

**Klaar als:** je kunt aanwijzen waar een externe API-response wordt omgezet naar het formaat dat de rest van de app verwacht.

---

## Opdracht 4 - `services/storage.py`: waar blijven favorieten?

**Lees:** `load_favorites`, `save_favorites` en `_write_favorites`.

**Doe:**
Sla in de app één grap op. Open daarna `favorites.json` in je editor.

**Vragen:**

- Onder welke categorie staat de grap?
- Welke velden heeft één opgeslagen grap?
- Wat gebeurt er als je dezelfde grap nog een keer opslaat?

**Extra:**
Verander de succesmelding in `save_favorites` en sla een nieuwe grap op.

**Klaar als:** je kunt uitleggen hoe een grap van de UI in `favorites.json` terechtkomt.

---

## Opdracht 5 - `templates/index.html`: welke elementen bestaan er?

**Lees:** de bovenkant van de pagina, de navigatie en de joke-card.

**Doe:**
Zoek alle `id="..."`-attributen. Veel daarvan worden in `static/js/app.js` gebruikt.

**Opdracht:**
Verander de footertekst en zet je eigen naam erin. Herlaad de pagina.

**Extra:**
Voeg onder het zoekvak een korte statische tip toe, bijvoorbeeld: "Tip: gebruik één of twee woorden."

**Klaar als:** je het verband ziet tussen een `id` in de HTML en `getElementById` in de JavaScript.

---

## Opdracht 6 - `static/js/app.js`: state en categorieën

**Lees:** het `state`-object, `renderCategoryPills` en `selectCategory`.

**Doe:**
Voeg in `selectCategory` een regel toe:

```js
console.log("Gekozen categorie:", key);
```

Open de browserconsole met F12 en klik op een categorie.

**Extra:**
Zet de beginwaarde van `selectedCategory` op `"programming"` in plaats van `"random"`. Herlaad de pagina en kijk welke pill actief is.

**Klaar als:** je begrijpt dat de UI geen grap ophaalt bij het kiezen van een categorie, maar alleen de keuze onthoudt.

---

## Opdracht 7 - `static/js/app.js`: netwerkverkeer

**Lees:** `fetchJoke`, `searchJoke` en `requestJson`.

**Doe:**
Open het tabblad Network in de browserontwikkelaarstools. Klik op **Get a joke**.

**Vragen:**

- Welke URL wordt aangeroepen?
- Welke queryparameters zie je?
- Wat doet de parameter `seen`?
- Wat gebeurt er als de server met een foutstatus antwoordt?

**Extra:**
Log de volledige URL voordat `fetch` wordt uitgevoerd.

**Klaar als:** je een verzoek kunt volgen van knop → JavaScript → Flask-route → externe API → scherm.

---

## Opdracht 8 - Favorieten in de UI

**Lees:** `loadFavorites`, `createFavoriteCard` en `renderFavorites`.

**Doe:**
Verander in `createFavoriteCard` het bronlabel van `// JokeAPI` naar `bron: JokeAPI`. Herlaad de favorieten.

**Extra:**
Pas de lege-staat-tekst aan wanneer je een filter gebruikt waar niets in zit.

**Klaar als:** je begrijpt hoe de JSON van `/api/favorites` wordt omgezet naar kaarten op het scherm.

---

## Opdracht 9 - `static/css/style.css`: sfeer aanpassen

**Lees:** `.aurora-canvas`, `.cyber-card` en `.cyber-tile`.

**Doe:**
Verander de randkleur van `.cyber-card` naar cyaan. Herlaad de pagina.

**Extra:**
Maak de gloed van `.brand-title-gradient` sterker of juist zwakker.

**Klaar als:** je weet welke CSS-klassen door de HTML en JavaScript worden gebruikt.

---

## Opdracht 10 - Zelf een kleine feature: reset geziene grappen

**Doel:**
Een knop toevoegen die de lijst met geziene grappen wist, zodat je binnen dezelfde sessie opnieuw grappen kunt krijgen.

**Stappen:**

1. Voeg in `templates/index.html` een knop toe naast **Get a joke**, met een eigen `id`.
2. Zoek die knop op in `static/js/app.js` met `getElementById`.
3. Schrijf een functie die `state.seenIds` leegmaakt en `sessionStorage` verwijdert.
4. Toon een toastmelding, bijvoorbeeld: "Sessie gereset."
5. Koppel de knop aan de functie met `addEventListener`.

**Hints:**

- De opslagsleutel staat in `SEEN_STORAGE_KEY`.
- `state.seenIds.clear()` leegt de Set.
- `showToast(...)` bestaat al.

**Test:**
Vraag grappen op tot je de melding "No new jokes found..." ziet. Klik daarna op je reset-knop en probeer opnieuw.

**Klaar als:** je zelfstandig HTML, JavaScript-state en een event listener hebt gecombineerd.

---

## Opdracht 11 - Debuggen met een fout

**Doe:**
Verander in `static/js/app.js` expres één letter in een functienaam, bijvoorbeeld `fetchJoke` → `fetchJokee` bij de knop-listener.

**Stap 1:** Klik op **Get a joke**.
**Stap 2:** Open de console en lees de foutmelding.
**Stap 3:** Herstel de fout.

**Extra:**
Doe hetzelfde in Python: typ tijdelijk een verkeerde functienaam in `app.py` en lees de traceback in de terminal.

**Klaar als:** je een foutmelding van onder naar boven kunt lezen en de regel kunt aanwijzen waar het misgaat.

---

## Opdracht 12 - DevOps: back-up en herstel

**Doe:**
Maak een back-up van je favorieten:

```powershell
Copy-Item favorites.json favorites.backup.json
```

Verwijder daarna tijdelijk `favorites.json` en herlaad de favorieten in de app. Zet het bestand terug:

```powershell
Copy-Item favorites.backup.json favorites.json
```

**Vragen:**

- Wat gebeurt er zonder `favorites.json`?
- Waarom is een back-up belangrijk voordat je iets aanpast?

**Klaar als:** je hebt geoefend met een veilige back-up en herstelactie.

---

## Opdracht 13 - Veilig draaien

**Lees:** de laatste regels van `app.py`.

**Doe:**
Zet `debug=True` tijdelijk op `debug=False`, herstart de app en veroorzaak expres een fout.

**Vragen:**

- Waarom is `debug=True` handig tijdens ontwikkelen?
- Waarom is het gevaarlijk om dat op een publieke server te laten staan?

**Klaar als:** je het verschil kunt uitleggen tussen lokaal ontwikkelen en veilig draaien.

---

## Opdracht 14 - Git-discipline

Doe dit na elke opdracht:

```powershell
git status
git diff
git add <bestand>
git commit -m "Leeropdracht X: korte omschrijving"
```

Maak je iets stuk en wil je terug?

```powershell
git restore <bestand>
```

**Klaar als:** je gewend bent om kleine wijzigingen apart te committen, zodat je altijd terug kunt.

---

## Leerlog

Vul dit aan terwijl je bezig bent.

| Datum | Opdracht | Wat veranderde ik? | Wat gebeurde er? | Commit |
|---|---|---|---|---|
|  |  |  |  |  |

## Tip bij vastlopen

Vraag niet meteen om de oplossing, maar om een hint. Bijvoorbeeld:

- "Welke functie wordt hier aangeroepen?"
- "Waar komt deze variabele vandaan?"
- "Wat betekent deze foutmelding?"
- "Kun je me een klein stukje uitleg geven zonder het antwoord te verklappen?"

Zo leer je het patroon herkennen, en dat is precies wat je nodig hebt om later zelf nieuwe dingen te bouwen.
