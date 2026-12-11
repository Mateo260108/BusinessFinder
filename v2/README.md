# Acerca del proyecto - ES

## Introducción

Esta herramienta nació a partir de la idea de una ayuda para conseguir contactos en gran cantidad. El uso principal era (y sigue siendo) el encontrar contactos a los que proponer ofertas de trabajo. Por supuesto, también puede ser usado para otras muchas funciones, aunque eso ya depende del usuario.

Cabe aclarar que en ningún momento animo ni incito a utilizar este proyecto como manera de spam para las compañías o locales. No apoyo ese tipo de prácticas y no fue para lo que fue construida esta herramienta.

## V2

El proyecto se divide en 3 versiones principales: v1, v2 y v3. La v1 puso el proyecto en marcha desde la terminal y se cerró con la v1.8.1. La v2 transforma todo el proyecto en una interfaz web local: un pequeño servidor en Python que se abre en el navegador, con una página en 5 idiomas (inglés, español, francés, italiano y alemán) desde la que se hace todo el proceso sin tocar la terminal.

El motor sigue siendo el de la v1.8.1 (Overpass, scraping, traducción de keywords, cadenas y clasificación con proxdecay). La v2 se construye encima de él, y la v1 queda intacta como versión de terminal.

## Estructura

```text
├── api/
│   ├── __init__.py
│   └── overpass_pull.py
├── core/
│   ├── __init__.py
│   ├── config.py
│   ├── scraping.py
│   └── save_and_order.py
├── utils/
│   ├── __init__.py
│   ├── chain_splitter.py
│   ├── geofilter.py
│   └── translating.py
├── storage/
│   ├── categories_generator.py
│   ├── category_i18n.py
│   ├── categories.db
│   ├── translation_cache.db
│   └── universal_terms.json
├── static/
│   ├── index.html
│   ├── styles.css
│   ├── i18n.js
│   └── app.js
├── output/
├── app.py
├── pipeline.py
├── config.json
├── .env.example
├── requirements.txt
├── pyproject.toml
├── uv.lock
├── Iniciar BusinessFinder - Windows.bat
└── Iniciar BusinessFinder - Mac.command
```

## Funcionamiento

```text
api/
├── overpass_pull.py: mediante .env y solicitudes en formato Overpass QL, se comunica con la API de OpenStreetMap. Busca las áreas
                    administrativas que coinciden con el nombre introducido, extrae todos los sitios del sector elegido dentro del
                    área seleccionada, y obtiene las paradas de autobús y estaciones de tren de esa misma área. Si el servidor
                    principal falla, prueba con servidores espejo públicos. En la v2 además avisa al servidor de cada fase para
                    mostrar el progreso

core/
├── config.py: lee config.json, y extrae todas las variables relevantes para el resto de funciones
├── scraping.py: extrae número de teléfono, correo, y links de Instagram, Facebook y Linkedin de cada sitio con web mediante un web
│               scraping ligero y multihilo. En la v2 informa de cuántas webs lleva visitadas para la barra de progreso
│
├── save_and_order.py: incluye funciones de filtrado y el orden por relevancia y fase

utils/
├── chain_splitter.py: lee la lista de sitios y busca campos en común: terminaciones de correo iguales, números de teléfono que
│                       coinciden, mismos links de web o redes sociales... y los agrupa como cadena en un JSON, apartado de la lista de
│                       sitios únicos
│
├── geofilter.py: clasifica cada sitio mediante geo_features() de la librería proxdecay. Calcula s_global y s_local, la proximidad
│                   a estaciones de tren (decay de 1.415 km) y paradas de autobús (decay de 0.78 km), y asigna a cada sitio una de
│                   las cuatro fases. Después ordena los resultados según la fase elegida por el usuario
│
├── translating.py: traduce las palabras que interesan y las que se quieren evitar mediante MyMemory, y accede a la traducción de los
                    términos para los correos (discard_terms y max_priority) en los idiomas del país en el que se va a buscar. Guarda
                    un caché con las traducciones para ahorrar tiempo si el usuario vuelve a introducir los mismos inputs

storage/
├── categories_generator.py: genera categories.db a partir de la lista de categorías y sus traducciones
├── category_i18n.py: traducciones escritas a mano de los campos, actividades y las 441 categorías a los 5 idiomas de la página
├── categories.db: base de datos con las categorías, agrupadas por campo (ui_field) y actividad (ui_activity), con su nombre en cada idioma
├── translation_cache.db: el caché del que hablaba antes
├── universal_terms.json: traducciones ya hechas de discard_terms y max_priority a una serie de idiomas

static/
├── index.html: la página, una sola con cinco secciones (dónde, qué, palabras, columnas y búsqueda)
├── styles.css: el diseño, inspirado en la web de Apple con una paleta crema y desaturada
├── i18n.js: todos los textos de la página en los 5 idiomas
├── app.js: la lógica de la página: buscadores, selección, validación, barra de progreso y descargas

output/ -> carpeta donde terminan los resultados, una subcarpeta por búsqueda

app.py: el servidor local (FastAPI). Sirve la página, responde a sus consultas (países, sectores, áreas), lanza cada búsqueda en un
        hilo aparte, calcula el progreso y entrega los archivos para descargar. Al ejecutarlo abre el navegador solo
pipeline.py: sustituye a main.py. Une todas las fases en un mismo flujo, informa del progreso de cada una, traduce la columna del tipo
             de negocio y escribe el CSV (con y sin campos vacíos) y el JSON de cadenas

config.json: incluye todos los parámetros configurados de manera predeterminada, y que luego se importarán desde config.py. Para cada
            país incluye su código ISO, idiomas, prefijo telefónico y niveles administrativos (admin_levels) con el tipo de área
.env.example: sustituto de .env, puesto que contiene información delicada (USER_EMAIL y, opcionalmente, OVERPASS_URL, HOST, PORT y
              OPEN_BROWSER)
requirements.txt: archivo con todas las librerías externas utilizadas, incluidas fastapi, uvicorn y proxdecay
```

## Flujo de ejecución

```text
1. Idioma -> selector arriba a la derecha (EN, ES, FR, IT, DE). También es el idioma en el que se buscan las áreas y se escriben las palabras
2. Dónde -> país en un desplegable y, opcionalmente, un área concreta: se escribe un nombre, se pulsa Enter y aparece la lista de
           resultados (nombre en negrita y tipo de área debajo). Sin área se busca en todo el país
3. Qué -> buscador de sectores que filtra mientras se escribe, con "campo -> actividad" debajo de cada resultado. Se pueden elegir varios
4. Palabras -> "Palabras que te interesan" y "Palabras que quieres evitar", cada una con su botón de añadir (opcional)
5. Columnas -> casillas para cada columna, redes sociales en un desplegable y el análisis de ubicación con las cuatro fases:
    |--- a. Concentración generalizada (s_global alto, s_local alto)
    |--- b. Dispersión local en entorno concentrado (s_global alto, s_local bajo)
    |--- c. Concentración local en entorno disperso (s_global bajo, s_local alto)
    |--- d. Dispersión generalizada (s_global bajo, s_local bajo)
6. Búsqueda -> barra de progreso con el estado real (extracción, scraping, clasificación con proxdecay, cadenas y archivos)
7. Resultados -> iconos de CSV y JSON con el número de líneas y el peso, una casilla para incluir o no los resultados con campos vacíos
                y los botones de descarga
```

Los sitios se ordenan primero por relevancia (palabras) y, dentro de cada grupo, por lo bien que encajan con la fase elegida. Un valor se considera alto si está por encima de la mediana del área, y la cercanía a estaciones y paradas sirve como desempate.

## Cómo ejecutarlo

### Para quien solo quiere usarlo

1. Descargar la carpeta del proyecto (v2) y descomprimirla.
2. Hacer doble clic en el lanzador de tu sistema:
    - Windows: `Iniciar BusinessFinder - Windows.bat`
    - Mac: `Iniciar BusinessFinder - Mac.command`
3. La primera vez, el lanzador instala [uv](https://docs.astral.sh/uv/), que se encarga de descargar Python y las librerías necesarias. Tarda un par de minutos; las siguientes veces la web se abre casi al momento.
4. Se abre una ventana de terminal y la web en el navegador, en `http://127.0.0.1:8000`. La primera vez, la página pide un email de contacto, que OpenStreetMap exige para usar su servidor de mapas. Se guarda en `.env` y se puede cambiar al final de la página.
5. Para cerrar el programa, se cierra la ventana de terminal.

No hace falta instalar Python ni escribir ningún comando. Avisos posibles la primera vez:
- Windows puede mostrar "Windows protegió tu PC": pulsar "Más información" y luego "Ejecutar de todas formas".
- En Mac, si dice que no se puede abrir por ser de un desarrollador no identificado: clic derecho sobre el lanzador, "Abrir" y otra vez "Abrir".

### Para desarrollar

Con uv instalado, desde la carpeta `v2/`:

```text
uv run app.py
```

También funciona el método clásico: crear un entorno con `python -m venv venv`, instalar `requirements.txt` y ejecutar `app.py` (desde la terminal o con el botón de ejecutar de VS Code). Si no hay `.env` en `v2/`, se usa el de la v1.

## Versiones

`#v1` -> Versión de terminal, cerrada en la v1.8.1 (selección por territorio y clasificación con proxdecay)

`#v2` -> MODELO WEB. Interfaz web local en 5 idiomas que implementa todo el proyecto. Además:
- Nombres de los sectores y de la columna del tipo de negocio traducidos a mano a los 5 idiomas
- Corrección de cuatro etiquetas de OpenStreetMap mal escritas que no devolvían resultados (atelier, fashion_accessories, stand_builder, e-cigarette)
- El JSON de cadenas se genera siempre, y el CSV se puede descargar con o sin los resultados con campos vacíos

## Limitaciones

Este proyecto presenta algunas limitaciones. Como es una herramienta nacida de una necesidad personal, no hay planes para expandirlo a otros países más allá de los ya introducidos en config.json. Esto se debe a que cada país posee no solo lenguas diferentes, sino que también presenta una división administrativa diferente, lo que aumenta la cantidad de trabajo significativamente. Si alguien quiere añadir más territorios, tiene total libertad de copiar config.json y añadir ahí las relaciones entre áreas administrativas (admin_levels), prefijos telefónicos, idiomas...

Además:
- La API pública de Overpass limita el uso automatizado. Es necesario poner un email real en USER_EMAIL, ya que con el email genérico las consultas pueden ser rechazadas. Para un uso intensivo se recomienda una instancia propia de Overpass (OVERPASS_URL)
- La clasificación compara cada sitio con todos los demás, por lo que en áreas con miles de resultados esta fase puede tardar varios minutos
- Solo se puede hacer una búsqueda a la vez, y las búsquedas se olvidan al cerrar el servidor (los archivos quedan en output/)
- El CSV se separa con tabuladores, igual que en la v1




# About the project - EN

## Introduction

This tool was born from the idea of helping to gather contacts in large quantities. Its main purpose was (and still is) to find contacts to send job offers to. Of course, it can also be used for many other purposes, though that is entirely up to the user.

It should be clarified that at no point do I encourage or incite using this project as a way to spam companies or local businesses. I do not support such practices, and that is not what this tool was built for.

## V2

The project is divided into 3 main versions: v1, v2, and v3. v1 got the project running from the terminal and was closed with v1.8.1. v2 turns the whole project into a local web interface: a small Python server that opens in the browser, with a page in 5 languages (English, Spanish, French, Italian and German) from which the whole process is done without touching the terminal.

The engine is still the one from v1.8.1 (Overpass, scraping, keyword translation, chains and proxdecay classification). v2 is built on top of it, and v1 stays untouched as the terminal version.

## Structure

```text
├── api/
│   ├── __init__.py
│   └── overpass_pull.py
├── core/
│   ├── __init__.py
│   ├── config.py
│   ├── scraping.py
│   └── save_and_order.py
├── utils/
│   ├── __init__.py
│   ├── chain_splitter.py
│   ├── geofilter.py
│   └── translating.py
├── storage/
│   ├── categories_generator.py
│   ├── category_i18n.py
│   ├── categories.db
│   ├── translation_cache.db
│   └── universal_terms.json
├── static/
│   ├── index.html
│   ├── styles.css
│   ├── i18n.js
│   └── app.js
├── output/
├── app.py
├── pipeline.py
├── config.json
├── .env.example
├── requirements.txt
├── pyproject.toml
├── uv.lock
├── Iniciar BusinessFinder - Windows.bat
└── Iniciar BusinessFinder - Mac.command
```

## How it works

```text
api/
├── overpass_pull.py: using .env and Overpass QL formatted requests, it communicates with the OpenStreetMap API. It searches for the
                    administrative areas matching the name entered, retrieves every place of the chosen sector inside the selected
                    area, and gets the bus stops and train stations of that same area. If the main server fails, it tries public
                    mirror servers. In v2 it also tells the server about each phase so the progress can be shown

core/
├── config.py: reads config.json and extracts all relevant variables for the rest of the functions
├── scraping.py: extracts phone numbers, emails, and Instagram, Facebook and LinkedIn links from each place that has a website using
│               lightweight, multithreaded web scraping. In v2 it reports how many websites it has visited for the progress bar
│
├── save_and_order.py: includes filtering functions and ordering by relevance and phase

utils/
├── chain_splitter.py: reads the list of places and looks for common fields: matching email endings, matching phone numbers,
│                       same website or social media links... and groups them as a chain in a JSON file, separated from the list of
│                       unique places
│
├── geofilter.py: classifies each place using geo_features() from the proxdecay library. It computes s_global and s_local, the
│                   proximity to train stations (1.415 km decay) and bus stops (0.78 km decay), and assigns each place one of the
│                   four phases. It then orders the results according to the phase chosen by the user
│
├── translating.py: translates the words the user is interested in and the ones to avoid via MyMemory, and accesses the translation of
                    the email terms (discard_terms and max_priority) into the languages of the country being searched. It keeps a cache
                    of the translations to save time if the user re-enters the same inputs

storage/
├── categories_generator.py: builds categories.db from the list of categories and their translations
├── category_i18n.py: hand-written translations of the fields, activities and the 441 categories into the 5 languages of the page
├── categories.db: database with the categories, grouped by field (ui_field) and activity (ui_activity), with their name in each language
├── translation_cache.db: the cache mentioned above
├── universal_terms.json: pre-made translations of discard_terms and max_priority into a set of languages

static/
├── index.html: the page, a single one with five sections (where, what, words, columns and search)
├── styles.css: the design, inspired by Apple's website with a cream, desaturated palette
├── i18n.js: every text of the page in the 5 languages
├── app.js: the page logic: search boxes, selection, validation, progress bar and downloads

output/ -> folder where the results end up, one subfolder per search

app.py: the local server (FastAPI). It serves the page, answers its requests (countries, sectors, areas), runs each search in a
        separate thread, computes the progress and delivers the files to download. When run, it opens the browser by itself
pipeline.py: replaces main.py. It joins every phase into a single flow, reports the progress of each one, translates the business type
             column and writes the CSV (with and without empty fields) and the chains JSON

config.json: includes all default configured parameters, which are then imported from config.py. For each country it includes its
            ISO code, languages, phone prefix and administrative levels (admin_levels) with the type of area
.env.example: placeholder for .env, since it contains sensitive information (USER_EMAIL and, optionally, OVERPASS_URL, HOST, PORT and
              OPEN_BROWSER)
requirements.txt: file containing all external libraries used, including fastapi, uvicorn and proxdecay
```

## Execution flow

```text
1. Language -> picker at the top right (EN, ES, FR, IT, DE). It is also the language used to search areas and to type the words
2. Where -> country in a dropdown and, optionally, a specific area: type a name, press Enter and the list of results appears (name in
            bold and type of area underneath). Without an area, the whole country is searched
3. What -> sector search box that filters as you type, with "field -> activity" under each result. Several can be chosen
4. Words -> "What interests you" and "What doesn't", each with its own add button (optional)
5. Columns -> a checkbox per column, social media in a dropdown and the location analysis with the four phases:
    |--- a. Generalized concentration (high s_global, high s_local)
    |--- b. Local dispersion in a concentrated area (high s_global, low s_local)
    |--- c. Local concentration in a dispersed area (low s_global, high s_local)
    |--- d. Generalized dispersion (low s_global, low s_local)
6. Search -> progress bar with the real status (extraction, scraping, proxdecay classification, chains and files)
7. Results -> CSV and JSON icons with the number of lines and the size, a checkbox to include or exclude results with empty fields,
              and the download buttons
```

Places are ordered first by relevance (words) and, within each group, by how well they fit the chosen phase. A value counts as high when it is above the area's median, and proximity to stations and stops is used as a tie-breaker.

## How to run it

### If you just want to use it

1. Download the project folder (v2) and unzip it.
2. Double-click the launcher for your system:
    - Windows: `Iniciar BusinessFinder - Windows.bat`
    - Mac: `Iniciar BusinessFinder - Mac.command`
3. The first time, the launcher installs [uv](https://docs.astral.sh/uv/), which downloads Python and the libraries needed. It takes a couple of minutes; after that, the website opens almost at once.
4. A terminal window opens, and the website opens in the browser at `http://127.0.0.1:8000`. The first time, the page asks for a contact email, which OpenStreetMap requires to use its map server. It's saved in `.env` and can be changed at the bottom of the page.
5. To quit, close the terminal window.

There is no need to install Python or type any command. Possible warnings the first time:
- Windows may show "Windows protected your PC": click "More info" and then "Run anyway".
- On a Mac, if it says it can't be opened because it's from an unidentified developer: right-click the launcher, choose "Open" and then "Open" again.

### For development

With uv installed, from the `v2/` folder:

```text
uv run app.py
```

The classic way also works: create an environment with `python -m venv venv`, install `requirements.txt` and run `app.py` (from the terminal or with VS Code's run button). If there is no `.env` in `v2/`, the v1 one is used.

## Versions

`#v1` -> Terminal version, closed at v1.8.1 (territory selection and proxdecay classification)

`#v2` -> WEB MODEL. Local web interface in 5 languages implementing the entire project. Also:
- Sector names and the business type column translated by hand into the 5 languages
- Four misspelled OpenStreetMap tags that returned no results were fixed (atelier, fashion_accessories, stand_builder, e-cigarette)
- The chains JSON is always generated, and the CSV can be downloaded with or without the results with empty fields

## Limitations

This project has some limitations. Since it is a tool born out of a personal need, there are no plans to expand it to other countries beyond those already included in `config.json`. This is because each country not only has different languages, but also different administrative divisions, which significantly increases the workload. If anyone wants to add more territories, they are completely free to copy `config.json` and add the relationships between administrative areas (`admin_levels`), phone prefixes, languages, etc.

Also:
- The public Overpass API limits automated use. A real email is needed in `USER_EMAIL`, since queries with the generic email may be rejected. For heavy use, a self-hosted Overpass instance is recommended (`OVERPASS_URL`)
- The classification compares each place with all the others, so in areas with thousands of results this phase can take several minutes
- Only one search can run at a time, and searches are forgotten when the server is closed (the files stay in output/)
- The CSV is tab-separated, as in v1




# À propos du projet - FR

## Introduction

Cet outil est né de l'idée d'aider à obtenir des contacts en grande quantité. Son usage principal était (et reste) de trouver des contacts à qui proposer des offres d'emploi. Bien sûr, il peut aussi servir à bien d'autres choses, mais cela dépend de l'utilisateur.

Il faut préciser que je n'encourage ni n'incite à aucun moment à utiliser ce projet pour envoyer du spam aux entreprises ou aux commerces. Je ne soutiens pas ce type de pratiques, et ce n'est pas pour cela que cet outil a été construit.

## V2

Le projet se divise en 3 versions principales : v1, v2 et v3. La v1 a lancé le projet depuis le terminal et s'est terminée avec la v1.8.1. La v2 transforme tout le projet en une interface web locale : un petit serveur Python qui s'ouvre dans le navigateur, avec une page en 5 langues (anglais, espagnol, français, italien et allemand) depuis laquelle tout le processus se fait sans toucher au terminal.

Le moteur reste celui de la v1.8.1 (Overpass, scraping, traduction des mots-clés, chaînes et classification avec proxdecay). La v2 est construite par-dessus, et la v1 reste intacte comme version terminal.

## Structure

```text
├── api/
│   ├── __init__.py
│   └── overpass_pull.py
├── core/
│   ├── __init__.py
│   ├── config.py
│   ├── scraping.py
│   └── save_and_order.py
├── utils/
│   ├── __init__.py
│   ├── chain_splitter.py
│   ├── geofilter.py
│   └── translating.py
├── storage/
│   ├── categories_generator.py
│   ├── category_i18n.py
│   ├── categories.db
│   ├── translation_cache.db
│   └── universal_terms.json
├── static/
│   ├── index.html
│   ├── styles.css
│   ├── i18n.js
│   └── app.js
├── output/
├── app.py
├── pipeline.py
├── config.json
├── .env.example
├── requirements.txt
├── pyproject.toml
├── uv.lock
├── Iniciar BusinessFinder - Windows.bat
└── Iniciar BusinessFinder - Mac.command
```

## Fonctionnement

```text
api/
├── overpass_pull.py : grâce au .env et à des requêtes au format Overpass QL, il communique avec l'API d'OpenStreetMap. Il cherche les
                    zones administratives qui correspondent au nom saisi, récupère tous les lieux du secteur choisi dans la zone
                    sélectionnée, et obtient les arrêts de bus et les gares de cette même zone. Si le serveur principal échoue, il
                    essaie des serveurs miroirs publics. Dans la v2, il signale aussi chaque étape au serveur pour afficher la progression

core/
├── config.py : lit config.json et extrait toutes les variables utiles pour le reste des fonctions
├── scraping.py : extrait le numéro de téléphone, l'e-mail et les liens Instagram, Facebook et LinkedIn de chaque lieu qui a un site web,
│               grâce à un scraping léger et multithread. Dans la v2, il indique combien de sites il a visités pour la barre de progression
│
├── save_and_order.py : contient les fonctions de filtrage et le tri par pertinence et par phase

utils/
├── chain_splitter.py : lit la liste des lieux et cherche des champs en commun : mêmes terminaisons d'e-mail, numéros de téléphone
│                       identiques, mêmes liens web ou réseaux sociaux... et les regroupe en chaîne dans un JSON, à part de la liste des
│                       lieux uniques
│
├── geofilter.py : classe chaque lieu avec geo_features() de la bibliothèque proxdecay. Il calcule s_global et s_local, la proximité
│                   des gares (decay de 1,415 km) et des arrêts de bus (decay de 0,78 km), et attribue à chaque lieu l'une des quatre
│                   phases. Il trie ensuite les résultats selon la phase choisie par l'utilisateur
│
├── translating.py : traduit les mots qui intéressent l'utilisateur et ceux qu'il veut éviter avec MyMemory, et accède à la traduction
                    des termes des e-mails (discard_terms et max_priority) dans les langues du pays recherché. Il garde un cache des
                    traductions pour gagner du temps si l'utilisateur saisit à nouveau les mêmes mots

storage/
├── categories_generator.py : génère categories.db à partir de la liste des catégories et de leurs traductions
├── category_i18n.py : traductions écrites à la main des domaines, des activités et des 441 catégories dans les 5 langues de la page
├── categories.db : base de données des catégories, regroupées par domaine (ui_field) et activité (ui_activity), avec leur nom dans chaque langue
├── translation_cache.db : le cache mentionné plus haut
├── universal_terms.json : traductions déjà faites de discard_terms et max_priority dans plusieurs langues

static/
├── index.html : la page, une seule avec cinq sections (où, quoi, mots, colonnes et recherche)
├── styles.css : le design, inspiré du site d'Apple avec une palette crème et désaturée
├── i18n.js : tous les textes de la page dans les 5 langues
├── app.js : la logique de la page : recherches, sélection, validation, barre de progression et téléchargements

output/ -> dossier où arrivent les résultats, un sous-dossier par recherche

app.py : le serveur local (FastAPI). Il sert la page, répond à ses requêtes (pays, secteurs, zones), lance chaque recherche dans un
        thread à part, calcule la progression et fournit les fichiers à télécharger. Au lancement, il ouvre le navigateur tout seul
pipeline.py : remplace main.py. Il enchaîne toutes les étapes, signale la progression de chacune, traduit la colonne du type
             d'entreprise et écrit le CSV (avec et sans champs vides) et le JSON des chaînes

config.json : contient tous les paramètres par défaut, qui sont ensuite importés depuis config.py. Pour chaque pays, il indique son
            code ISO, ses langues, son indicatif téléphonique et ses niveaux administratifs (admin_levels) avec le type de zone
.env.example : modèle du .env, qui contient des informations sensibles (USER_EMAIL et, en option, OVERPASS_URL, HOST, PORT et
              OPEN_BROWSER)
requirements.txt : fichier avec toutes les bibliothèques externes utilisées, dont fastapi, uvicorn et proxdecay
```

## Déroulement

```text
1. Langue -> sélecteur en haut à droite (EN, ES, FR, IT, DE). C'est aussi la langue de recherche des zones et des mots saisis
2. Où -> pays dans une liste déroulante et, en option, une zone précise : on tape un nom, on appuie sur Entrée et la liste des
         résultats apparaît (nom en gras et type de zone dessous). Sans zone, on cherche dans tout le pays
3. Quoi -> recherche de secteurs qui filtre pendant la saisie, avec « domaine -> activité » sous chaque résultat. On peut en choisir plusieurs
4. Mots -> « Mots qui vous intéressent » et « Mots à éviter », chacun avec son bouton d'ajout (facultatif)
5. Colonnes -> une case par colonne, les réseaux sociaux dans un menu déroulant et l'analyse de l'emplacement avec les quatre phases :
    |--- a. Concentration généralisée (s_global élevé, s_local élevé)
    |--- b. Dispersion locale dans une zone concentrée (s_global élevé, s_local faible)
    |--- c. Concentration locale dans une zone dispersée (s_global faible, s_local élevé)
    |--- d. Dispersion généralisée (s_global faible, s_local faible)
6. Recherche -> barre de progression avec l'état réel (extraction, scraping, classification avec proxdecay, chaînes et fichiers)
7. Résultats -> icônes CSV et JSON avec le nombre de lignes et la taille, une case pour inclure ou non les résultats avec des champs
                vides, et les boutons de téléchargement
```

Les lieux sont triés d'abord par pertinence (mots) puis, dans chaque groupe, selon leur adéquation avec la phase choisie. Une valeur est considérée comme élevée si elle dépasse la médiane de la zone, et la proximité des gares et des arrêts sert à départager.

## Comment le lancer

### Pour simplement l'utiliser

1. Télécharger le dossier du projet (v2) et le décompresser.
2. Double-cliquer sur le lanceur de votre système :
    - Windows : `Iniciar BusinessFinder - Windows.bat`
    - Mac : `Iniciar BusinessFinder - Mac.command`
3. La première fois, le lanceur installe [uv](https://docs.astral.sh/uv/), qui télécharge Python et les bibliothèques nécessaires. Cela prend quelques minutes ; ensuite, le site s'ouvre presque immédiatement.
4. Une fenêtre de terminal s'ouvre, puis le site dans le navigateur, sur `http://127.0.0.1:8000`. La première fois, la page demande un e-mail de contact, exigé par OpenStreetMap pour utiliser son serveur cartographique. Il est enregistré dans `.env` et peut être modifié en bas de la page.
5. Pour quitter, fermer la fenêtre de terminal.

Pas besoin d'installer Python ni de taper une commande. Avertissements possibles la première fois :
- Windows peut afficher « Windows a protégé votre ordinateur » : cliquer sur « Informations complémentaires » puis « Exécuter quand même ».
- Sur Mac, s'il indique qu'il ne peut pas être ouvert car il provient d'un développeur non identifié : clic droit sur le lanceur, « Ouvrir », puis « Ouvrir » à nouveau.

### Pour développer

Avec uv installé, depuis le dossier `v2/` :

```text
uv run app.py
```

La méthode classique fonctionne aussi : créer un environnement avec `python -m venv venv`, installer `requirements.txt` et lancer `app.py` (depuis le terminal ou avec le bouton d'exécution de VS Code). S'il n'y a pas de `.env` dans `v2/`, celui de la v1 est utilisé.

## Versions

`#v1` -> Version terminal, terminée avec la v1.8.1 (sélection par territoire et classification avec proxdecay)

`#v2` -> MODÈLE WEB. Interface web locale en 5 langues qui intègre tout le projet. En plus :
- Noms des secteurs et colonne du type d'entreprise traduits à la main dans les 5 langues
- Correction de quatre tags OpenStreetMap mal écrits qui ne renvoyaient aucun résultat (atelier, fashion_accessories, stand_builder, e-cigarette)
- Le JSON des chaînes est toujours généré, et le CSV peut être téléchargé avec ou sans les résultats aux champs vides

## Limites

Ce projet a quelques limites. Comme c'est un outil né d'un besoin personnel, il n'est pas prévu de l'étendre à d'autres pays que ceux déjà présents dans `config.json`. En effet, chaque pays a non seulement des langues différentes, mais aussi un découpage administratif différent, ce qui augmente beaucoup le travail. Si quelqu'un veut ajouter d'autres territoires, il est libre de copier `config.json` et d'y ajouter les relations entre zones administratives (`admin_levels`), les indicatifs téléphoniques, les langues...

De plus :
- L'API publique d'Overpass limite l'usage automatisé. Il faut mettre un vrai e-mail dans `USER_EMAIL`, car avec l'e-mail générique les requêtes peuvent être refusées. Pour un usage intensif, une instance Overpass propre est recommandée (`OVERPASS_URL`)
- La classification compare chaque lieu à tous les autres : dans des zones avec des milliers de résultats, cette étape peut prendre plusieurs minutes
- Une seule recherche peut tourner à la fois, et les recherches sont oubliées à la fermeture du serveur (les fichiers restent dans output/)
- Le CSV est séparé par des tabulations, comme dans la v1




# Informazioni sul progetto - IT

## Introduzione

Questo strumento è nato dall'idea di aiutare a ottenere contatti in grandi quantità. L'uso principale era (e resta) trovare contatti a cui proporre offerte di lavoro. Naturalmente può servire anche per molti altri scopi, ma questo dipende dall'utente.

Va chiarito che in nessun momento incoraggio o invito a usare questo progetto per inviare spam ad aziende o locali. Non sostengo questo tipo di pratiche, e non è per questo che lo strumento è stato costruito.

## V2

Il progetto si divide in 3 versioni principali: v1, v2 e v3. La v1 ha avviato il progetto dal terminale e si è chiusa con la v1.8.1. La v2 trasforma tutto il progetto in un'interfaccia web locale: un piccolo server Python che si apre nel browser, con una pagina in 5 lingue (inglese, spagnolo, francese, italiano e tedesco) da cui si svolge tutto il processo senza toccare il terminale.

Il motore resta quello della v1.8.1 (Overpass, scraping, traduzione delle parole chiave, catene e classificazione con proxdecay). La v2 è costruita sopra di esso, e la v1 resta intatta come versione da terminale.

## Struttura

```text
├── api/
│   ├── __init__.py
│   └── overpass_pull.py
├── core/
│   ├── __init__.py
│   ├── config.py
│   ├── scraping.py
│   └── save_and_order.py
├── utils/
│   ├── __init__.py
│   ├── chain_splitter.py
│   ├── geofilter.py
│   └── translating.py
├── storage/
│   ├── categories_generator.py
│   ├── category_i18n.py
│   ├── categories.db
│   ├── translation_cache.db
│   └── universal_terms.json
├── static/
│   ├── index.html
│   ├── styles.css
│   ├── i18n.js
│   └── app.js
├── output/
├── app.py
├── pipeline.py
├── config.json
├── .env.example
├── requirements.txt
├── pyproject.toml
├── uv.lock
├── Iniciar BusinessFinder - Windows.bat
└── Iniciar BusinessFinder - Mac.command
```

## Funzionamento

```text
api/
├── overpass_pull.py: tramite .env e richieste in formato Overpass QL, comunica con l'API di OpenStreetMap. Cerca le aree
                    amministrative che corrispondono al nome inserito, estrae tutti i luoghi del settore scelto nell'area
                    selezionata, e ottiene le fermate dell'autobus e le stazioni ferroviarie della stessa area. Se il server
                    principale non risponde, prova con server mirror pubblici. Nella v2 avvisa anche il server di ogni fase per
                    mostrare l'avanzamento

core/
├── config.py: legge config.json ed estrae tutte le variabili utili per il resto delle funzioni
├── scraping.py: estrae numero di telefono, e-mail e link di Instagram, Facebook e LinkedIn di ogni luogo con sito web tramite uno
│               scraping leggero e multithread. Nella v2 indica quanti siti ha visitato per la barra di avanzamento
│
├── save_and_order.py: include le funzioni di filtro e l'ordinamento per rilevanza e fase

utils/
├── chain_splitter.py: legge l'elenco dei luoghi e cerca campi in comune: stesse terminazioni e-mail, numeri di telefono uguali,
│                       stessi link web o social... e li raggruppa come catena in un JSON, separato dall'elenco dei luoghi unici
│
├── geofilter.py: classifica ogni luogo con geo_features() della libreria proxdecay. Calcola s_global e s_local, la vicinanza alle
│                   stazioni ferroviarie (decay di 1,415 km) e alle fermate dell'autobus (decay di 0,78 km), e assegna a ogni luogo
│                   una delle quattro fasi. Poi ordina i risultati secondo la fase scelta dall'utente
│
├── translating.py: traduce le parole che interessano all'utente e quelle da evitare con MyMemory, e accede alla traduzione dei
                    termini delle e-mail (discard_terms e max_priority) nelle lingue del paese in cui si cerca. Tiene una cache delle
                    traduzioni per risparmiare tempo se l'utente inserisce di nuovo gli stessi termini

storage/
├── categories_generator.py: genera categories.db a partire dall'elenco delle categorie e dalle loro traduzioni
├── category_i18n.py: traduzioni scritte a mano dei campi, delle attività e delle 441 categorie nelle 5 lingue della pagina
├── categories.db: database delle categorie, raggruppate per campo (ui_field) e attività (ui_activity), con il nome in ogni lingua
├── translation_cache.db: la cache di cui parlavo prima
├── universal_terms.json: traduzioni già pronte di discard_terms e max_priority in varie lingue

static/
├── index.html: la pagina, una sola con cinque sezioni (dove, cosa, parole, colonne e ricerca)
├── styles.css: il design, ispirato al sito di Apple con una palette crema e desaturata
├── i18n.js: tutti i testi della pagina nelle 5 lingue
├── app.js: la logica della pagina: ricerche, selezione, validazione, barra di avanzamento e download

output/ -> cartella dove finiscono i risultati, una sottocartella per ricerca

app.py: il server locale (FastAPI). Serve la pagina, risponde alle sue richieste (paesi, settori, aree), avvia ogni ricerca in un
        thread separato, calcola l'avanzamento e fornisce i file da scaricare. All'avvio apre il browser da solo
pipeline.py: sostituisce main.py. Unisce tutte le fasi in un unico flusso, comunica l'avanzamento di ciascuna, traduce la colonna del
             tipo di attività e scrive il CSV (con e senza campi vuoti) e il JSON delle catene

config.json: contiene tutti i parametri predefiniti, che poi vengono importati da config.py. Per ogni paese indica il codice ISO, le
            lingue, il prefisso telefonico e i livelli amministrativi (admin_levels) con il tipo di area
.env.example: modello del .env, che contiene informazioni sensibili (USER_EMAIL e, facoltativamente, OVERPASS_URL, HOST, PORT e
              OPEN_BROWSER)
requirements.txt: file con tutte le librerie esterne usate, tra cui fastapi, uvicorn e proxdecay
```

## Flusso di esecuzione

```text
1. Lingua -> selettore in alto a destra (EN, ES, FR, IT, DE). È anche la lingua in cui si cercano le aree e si scrivono le parole
2. Dove -> paese in un menu a tendina e, facoltativamente, un'area precisa: si scrive un nome, si preme Invio e appare l'elenco dei
           risultati (nome in grassetto e tipo di area sotto). Senza area si cerca in tutto il paese
3. Cosa -> ricerca dei settori che filtra mentre si scrive, con "campo -> attività" sotto ogni risultato. Se ne possono scegliere diversi
4. Parole -> "Parole che ti interessano" e "Parole da evitare", ciascuna con il suo pulsante per aggiungere (facoltativo)
5. Colonne -> una casella per colonna, i social in un menu a tendina e l'analisi della posizione con le quattro fasi:
    |--- a. Concentrazione generalizzata (s_global alto, s_local alto)
    |--- b. Dispersione locale in un'area concentrata (s_global alto, s_local basso)
    |--- c. Concentrazione locale in un'area dispersa (s_global basso, s_local alto)
    |--- d. Dispersione generalizzata (s_global basso, s_local basso)
6. Ricerca -> barra di avanzamento con lo stato reale (estrazione, scraping, classificazione con proxdecay, catene e file)
7. Risultati -> icone CSV e JSON con il numero di righe e il peso, una casella per includere o meno i risultati con campi vuoti e i
                pulsanti di download
```

I luoghi sono ordinati prima per rilevanza (parole) e, all'interno di ogni gruppo, per quanto si adattano alla fase scelta. Un valore è considerato alto se supera la mediana dell'area, e la vicinanza a stazioni e fermate serve da criterio di spareggio.

## Come avviarlo

### Per chi vuole solo usarlo

1. Scaricare la cartella del progetto (v2) e decomprimerla.
2. Fare doppio clic sul launcher del proprio sistema:
    - Windows: `Iniciar BusinessFinder - Windows.bat`
    - Mac: `Iniciar BusinessFinder - Mac.command`
3. La prima volta, il launcher installa [uv](https://docs.astral.sh/uv/), che scarica Python e le librerie necessarie. Ci vuole qualche minuto; le volte successive il sito si apre quasi subito.
4. Si apre una finestra del terminale e il sito nel browser, su `http://127.0.0.1:8000`. La prima volta, la pagina chiede un'e-mail di contatto, richiesta da OpenStreetMap per usare il suo server di mappe. Viene salvata in `.env` e si può cambiare in fondo alla pagina.
5. Per chiudere il programma, chiudere la finestra del terminale.

Non serve installare Python né scrivere comandi. Possibili avvisi la prima volta:
- Windows può mostrare "PC protetto da Windows": fare clic su "Ulteriori informazioni" e poi "Esegui comunque".
- Su Mac, se dice che non si può aprire perché proviene da uno sviluppatore non identificato: clic destro sul launcher, "Apri" e di nuovo "Apri".

### Per sviluppare

Con uv installato, dalla cartella `v2/`:

```text
uv run app.py
```

Funziona anche il metodo classico: creare un ambiente con `python -m venv venv`, installare `requirements.txt` e avviare `app.py` (dal terminale o con il pulsante di esecuzione di VS Code). Se non c'è un `.env` in `v2/`, si usa quello della v1.

## Versioni

`#v1` -> Versione da terminale, chiusa con la v1.8.1 (selezione per territorio e classificazione con proxdecay)

`#v2` -> MODELLO WEB. Interfaccia web locale in 5 lingue che implementa tutto il progetto. Inoltre:
- Nomi dei settori e colonna del tipo di attività tradotti a mano nelle 5 lingue
- Correzione di quattro tag di OpenStreetMap scritti male che non restituivano risultati (atelier, fashion_accessories, stand_builder, e-cigarette)
- Il JSON delle catene viene sempre generato, e il CSV si può scaricare con o senza i risultati con campi vuoti

## Limitazioni

Questo progetto ha alcune limitazioni. Essendo uno strumento nato da un'esigenza personale, non è previsto di estenderlo ad altri paesi oltre a quelli già presenti in `config.json`. Questo perché ogni paese non ha solo lingue diverse, ma anche una divisione amministrativa diversa, il che aumenta molto il lavoro. Chi vuole aggiungere altri territori è libero di copiare `config.json` e aggiungervi le relazioni tra aree amministrative (`admin_levels`), prefissi telefonici, lingue...

Inoltre:
- L'API pubblica di Overpass limita l'uso automatizzato. Serve un'e-mail reale in `USER_EMAIL`, perché con l'e-mail generica le richieste possono essere rifiutate. Per un uso intensivo si consiglia un'istanza Overpass propria (`OVERPASS_URL`)
- La classificazione confronta ogni luogo con tutti gli altri, quindi in aree con migliaia di risultati questa fase può richiedere diversi minuti
- Si può fare una sola ricerca alla volta, e le ricerche vengono dimenticate alla chiusura del server (i file restano in output/)
- Il CSV è separato da tabulazioni, come nella v1




# Über das Projekt - DE

## Einführung

Dieses Tool entstand aus der Idee, beim Sammeln von Kontakten in großer Menge zu helfen. Der Hauptzweck war (und ist) es, Kontakte zu finden, denen man Stellenangebote vorschlagen kann. Natürlich kann es auch für viele andere Zwecke genutzt werden, das liegt aber beim Nutzer.

Ich möchte klarstellen, dass ich zu keinem Zeitpunkt dazu ermutige oder anrege, dieses Projekt zum Versenden von Spam an Unternehmen oder Geschäfte zu nutzen. Ich unterstütze solche Praktiken nicht, und dafür wurde dieses Tool nicht gebaut.

## V2

Das Projekt ist in 3 Hauptversionen unterteilt: v1, v2 und v3. Die v1 hat das Projekt über das Terminal in Gang gebracht und wurde mit der v1.8.1 abgeschlossen. Die v2 verwandelt das ganze Projekt in eine lokale Weboberfläche: ein kleiner Python-Server, der sich im Browser öffnet, mit einer Seite in 5 Sprachen (Englisch, Spanisch, Französisch, Italienisch und Deutsch), über die der ganze Ablauf ohne Terminal läuft.

Der Motor ist weiterhin der der v1.8.1 (Overpass, Scraping, Übersetzung der Schlüsselwörter, Ketten und Klassifizierung mit proxdecay). Die v2 baut darauf auf, und die v1 bleibt unverändert als Terminal-Version.

## Struktur

```text
├── api/
│   ├── __init__.py
│   └── overpass_pull.py
├── core/
│   ├── __init__.py
│   ├── config.py
│   ├── scraping.py
│   └── save_and_order.py
├── utils/
│   ├── __init__.py
│   ├── chain_splitter.py
│   ├── geofilter.py
│   └── translating.py
├── storage/
│   ├── categories_generator.py
│   ├── category_i18n.py
│   ├── categories.db
│   ├── translation_cache.db
│   └── universal_terms.json
├── static/
│   ├── index.html
│   ├── styles.css
│   ├── i18n.js
│   └── app.js
├── output/
├── app.py
├── pipeline.py
├── config.json
├── .env.example
├── requirements.txt
├── pyproject.toml
├── uv.lock
├── Iniciar BusinessFinder - Windows.bat
└── Iniciar BusinessFinder - Mac.command
```

## Funktionsweise

```text
api/
├── overpass_pull.py: kommuniziert über .env und Anfragen im Overpass-QL-Format mit der OpenStreetMap-API. Es sucht die
                    Verwaltungsgebiete, die zum eingegebenen Namen passen, holt alle Orte der gewählten Branche im ausgewählten
                    Gebiet und ermittelt die Bushaltestellen und Bahnhöfe desselben Gebiets. Fällt der Hauptserver aus, versucht es
                    öffentliche Spiegelserver. In der v2 meldet es dem Server außerdem jede Phase, um den Fortschritt anzuzeigen

core/
├── config.py: liest config.json und extrahiert alle relevanten Variablen für die übrigen Funktionen
├── scraping.py: extrahiert Telefonnummer, E-Mail sowie Instagram-, Facebook- und LinkedIn-Links jedes Ortes mit Website über ein
│               leichtes, mehrthreadiges Web-Scraping. In der v2 meldet es, wie viele Websites schon besucht wurden, für den Fortschrittsbalken
│
├── save_and_order.py: enthält die Filterfunktionen und die Sortierung nach Relevanz und Phase

utils/
├── chain_splitter.py: liest die Liste der Orte und sucht gemeinsame Felder: gleiche E-Mail-Endungen, übereinstimmende
│                       Telefonnummern, gleiche Website- oder Social-Media-Links... und gruppiert sie als Kette in einer JSON-Datei,
│                       getrennt von der Liste der einzelnen Orte
│
├── geofilter.py: klassifiziert jeden Ort mit geo_features() aus der Bibliothek proxdecay. Es berechnet s_global und s_local, die Nähe
│                   zu Bahnhöfen (Decay von 1,415 km) und Bushaltestellen (Decay von 0,78 km), und weist jedem Ort eine der vier
│                   Phasen zu. Danach sortiert es die Ergebnisse nach der vom Nutzer gewählten Phase
│
├── translating.py: übersetzt die Wörter, die den Nutzer interessieren, und die, die er vermeiden will, über MyMemory, und greift auf
                    die Übersetzung der E-Mail-Begriffe (discard_terms und max_priority) in die Sprachen des gesuchten Landes zu. Es
                    speichert die Übersetzungen in einem Cache, um Zeit zu sparen, wenn dieselben Eingaben erneut kommen

storage/
├── categories_generator.py: erzeugt categories.db aus der Liste der Kategorien und ihren Übersetzungen
├── category_i18n.py: von Hand geschriebene Übersetzungen der Bereiche, Tätigkeiten und der 441 Kategorien in die 5 Sprachen der Seite
├── categories.db: Datenbank mit den Kategorien, gruppiert nach Bereich (ui_field) und Tätigkeit (ui_activity), mit ihrem Namen in jeder Sprache
├── translation_cache.db: der oben erwähnte Cache
├── universal_terms.json: fertige Übersetzungen von discard_terms und max_priority in mehrere Sprachen

static/
├── index.html: die Seite, eine einzige mit fünf Abschnitten (wo, was, Wörter, Spalten und Suche)
├── styles.css: das Design, inspiriert von der Apple-Website, mit einer cremefarbenen, entsättigten Palette
├── i18n.js: alle Texte der Seite in den 5 Sprachen
├── app.js: die Logik der Seite: Suchfelder, Auswahl, Prüfung, Fortschrittsbalken und Downloads

output/ -> Ordner, in dem die Ergebnisse landen, ein Unterordner pro Suche

app.py: der lokale Server (FastAPI). Er liefert die Seite aus, beantwortet ihre Anfragen (Länder, Branchen, Gebiete), startet jede
        Suche in einem eigenen Thread, berechnet den Fortschritt und stellt die Dateien zum Download bereit. Beim Start öffnet er
        den Browser selbst
pipeline.py: ersetzt main.py. Es verbindet alle Phasen zu einem Ablauf, meldet den Fortschritt jeder Phase, übersetzt die Spalte mit
             der Art des Geschäfts und schreibt die CSV (mit und ohne leere Felder) und die JSON-Datei der Ketten

config.json: enthält alle Standardparameter, die dann über config.py importiert werden. Für jedes Land enthält sie den ISO-Code, die
            Sprachen, die Telefonvorwahl und die Verwaltungsebenen (admin_levels) mit der Art des Gebiets
.env.example: Vorlage für .env, da diese sensible Daten enthält (USER_EMAIL und optional OVERPASS_URL, HOST, PORT und
              OPEN_BROWSER)
requirements.txt: Datei mit allen verwendeten externen Bibliotheken, darunter fastapi, uvicorn und proxdecay
```

## Ablauf

```text
1. Sprache -> Auswahl oben rechts (EN, ES, FR, IT, DE). Es ist auch die Sprache, in der Gebiete gesucht und Wörter eingegeben werden
2. Wo -> Land in einem Dropdown und optional ein bestimmtes Gebiet: einen Namen eingeben, Enter drücken, und die Liste der Ergebnisse
         erscheint (Name fett, Art des Gebiets darunter). Ohne Gebiet wird im ganzen Land gesucht
3. Was -> Branchensuche, die beim Tippen filtert, mit „Bereich -> Tätigkeit" unter jedem Ergebnis. Mehrere können gewählt werden
4. Wörter -> „Wörter, die dich interessieren" und „Wörter, die du vermeiden willst", jeweils mit eigenem Hinzufügen-Knopf (optional)
5. Spalten -> ein Kästchen pro Spalte, soziale Netzwerke in einem Dropdown und die Standortanalyse mit den vier Phasen:
    |--- a. Allgemeine Konzentration (hohes s_global, hohes s_local)
    |--- b. Lokale Streuung in einem konzentrierten Gebiet (hohes s_global, niedriges s_local)
    |--- c. Lokale Konzentration in einem gestreuten Gebiet (niedriges s_global, hohes s_local)
    |--- d. Allgemeine Streuung (niedriges s_global, niedriges s_local)
6. Suche -> Fortschrittsbalken mit dem echten Stand (Abruf, Scraping, Klassifizierung mit proxdecay, Ketten und Dateien)
7. Ergebnisse -> CSV- und JSON-Symbole mit Zeilenzahl und Größe, ein Kästchen, um Ergebnisse mit leeren Feldern ein- oder auszuschließen,
                 und die Download-Knöpfe
```

Die Orte werden zuerst nach Relevanz (Wörter) sortiert und innerhalb jeder Gruppe danach, wie gut sie zur gewählten Phase passen. Ein Wert gilt als hoch, wenn er über dem Median des Gebiets liegt, und die Nähe zu Bahnhöfen und Haltestellen entscheidet bei Gleichstand.

## So startest du es

### Wenn du es nur benutzen willst

1. Den Projektordner (v2) herunterladen und entpacken.
2. Den Starter für dein System doppelklicken:
    - Windows: `Iniciar BusinessFinder - Windows.bat`
    - Mac: `Iniciar BusinessFinder - Mac.command`
3. Beim ersten Mal installiert der Starter [uv](https://docs.astral.sh/uv/), das Python und die nötigen Bibliotheken herunterlädt. Das dauert ein paar Minuten; danach öffnet sich die Website fast sofort.
4. Ein Terminalfenster öffnet sich und die Website im Browser unter `http://127.0.0.1:8000`. Beim ersten Mal fragt die Seite nach einer Kontakt-E-Mail, die OpenStreetMap für seinen Kartenserver verlangt. Sie wird in `.env` gespeichert und kann unten auf der Seite geändert werden.
5. Zum Beenden das Terminalfenster schließen.

Python muss nicht installiert und kein Befehl eingegeben werden. Mögliche Warnungen beim ersten Mal:
- Windows zeigt eventuell „Der Computer wurde durch Windows geschützt": auf „Weitere Informationen" und dann „Trotzdem ausführen" klicken.
- Auf dem Mac, falls es heißt, die Datei stamme von einem nicht verifizierten Entwickler: Rechtsklick auf den Starter, „Öffnen" und noch einmal „Öffnen".

### Zum Entwickeln

Mit installiertem uv, im Ordner `v2/`:

```text
uv run app.py
```

Der klassische Weg funktioniert auch: eine Umgebung mit `python -m venv venv` anlegen, `requirements.txt` installieren und `app.py` starten (im Terminal oder mit dem Ausführen-Knopf von VS Code). Gibt es keine `.env` in `v2/`, wird die der v1 verwendet.

## Versionen

`#v1` -> Terminal-Version, abgeschlossen mit der v1.8.1 (Auswahl nach Gebiet und Klassifizierung mit proxdecay)

`#v2` -> WEBMODELL. Lokale Weboberfläche in 5 Sprachen, die das ganze Projekt umsetzt. Außerdem:
- Branchennamen und die Spalte mit der Art des Geschäfts von Hand in die 5 Sprachen übersetzt
- Vier falsch geschriebene OpenStreetMap-Tags korrigiert, die keine Ergebnisse lieferten (atelier, fashion_accessories, stand_builder, e-cigarette)
- Die JSON-Datei der Ketten wird immer erzeugt, und die CSV kann mit oder ohne Ergebnisse mit leeren Feldern heruntergeladen werden

## Einschränkungen

Dieses Projekt hat einige Einschränkungen. Da es aus einem persönlichen Bedarf entstanden ist, ist nicht geplant, es auf andere Länder als die bereits in `config.json` enthaltenen auszuweiten. Jedes Land hat nicht nur andere Sprachen, sondern auch eine andere Verwaltungsgliederung, was den Aufwand stark erhöht. Wer weitere Gebiete hinzufügen möchte, kann `config.json` gerne kopieren und dort die Beziehungen zwischen Verwaltungsgebieten (`admin_levels`), Telefonvorwahlen, Sprachen usw. ergänzen.

Außerdem:
- Die öffentliche Overpass-API begrenzt die automatisierte Nutzung. In `USER_EMAIL` muss eine echte E-Mail stehen, da Anfragen mit der generischen E-Mail abgelehnt werden können. Für intensive Nutzung wird eine eigene Overpass-Instanz empfohlen (`OVERPASS_URL`)
- Die Klassifizierung vergleicht jeden Ort mit allen anderen, daher kann diese Phase in Gebieten mit Tausenden von Ergebnissen mehrere Minuten dauern
- Es kann nur eine Suche gleichzeitig laufen, und Suchen gehen beim Schließen des Servers verloren (die Dateien bleiben in output/)
- Die CSV ist mit Tabulatoren getrennt, wie in der v1
