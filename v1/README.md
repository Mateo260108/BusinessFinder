# Acerca del proyecto - ES

## Introducción

Esta herramienta nació a partir de la idea de una ayuda para conseguir contactos en gran cantidad. El uso principal era (y sigue siendo) el encontrar contactos a los que proponer ofertas de trabajo. Por supuesto, también puede ser usado para otras muchas funciones, aunque eso ya depende del usuario.

Cabe aclarar que en ningún momento animo ni incito a utilizar este proyecto como manera de spam para las compañías o locales. No apoyo ese tipo de prácticas y no fue para lo que fue construida esta herramienta.

## V1

El proyecto se divide en 3 versiones principales: v1, v2 y v3. De momento, sólamente la v1 está bajo funcionamiento, mientras que la v2 y la v3 quedan como planes a futuros, siendo la v2 la próxima gran actualización, la cual transformará toda la estructura del proyecto en un .html con una interfaz más agradable para el usuario. 

La v1 se encarga principalmente de poner el proyecto a dar sus primeros pasos. Con la v1.8.1 se cierra esta versión: ya se pueden realizar todas las acciones que había planeadas, y el siguiente paso es la interfaz web local (v2).

## Estructura

```text
├── api/
│   ├── __init__.py
│   └── overpass_pull.py        
├── core/
│   ├── __init__.py
│   ├── config.py               
│   ├── scraping.py             
│   ├── selection.py            
│   └── save_and_order.py       
├── utils/
│   ├── __init__.py
│   ├── chain_splitter.py       
│   ├── geofilter.py            
│   ├── mailer.py               
│   └── translating.py          
├── storage/
│   ├── categories_generator.py
│   ├── categories.db
│   ├── translation_cache.db  
│   └── universal_terms.json   
├── output/                     
├── main.py                     
├── config.json                 
├── .env.example                
└── requirements.txt
```

## Funcionamiento

```text
api/
├── overpass_pull.py: mediante .env y solicitudes en formato Overpass QL, se comunica con la API de OpenStreetMap. Busca las áreas 
                    administrativas que coinciden con el nombre introducido, extrae todos los sitios del sector elegido dentro del 
                    área seleccionada, y obtiene las paradas de autobús y estaciones de tren de esa misma área. Si el servidor 
                    principal falla, prueba con servidores espejo públicos

core/
├── config.py: lee config.json, y extrae todas las variables relevantes para el resto de funciones
├── scraping.py: extrae número de teléfono, correo, y links de Instagram, Facebook y Linkedin de cada sitio con web mediante un web    
│               scraping ligero. Además, hace esta extracción mediante una arquitectura multihilo, lo que permite reducir el tiempo de 
│               manera significativa
│
├── selection.py: menús de la terminal para elegir el país, el área administrativa (lista enumerada con nombre y tipo de área) y el 
│               sector (campo -> actividad -> categorías)
│
├── save_and_order.py: incluye funciones de filtrado, el orden por relevancia y fase, y la función de guardado de los resultados en un CSV

utils/
├── chain_splitter.py: lee la lista de sitios y busca campos en común: terminaciones de correo iguales, números de teléforo que 
│                       coinciden, mismos links de web o redes sociales... y los agrupa como cadena en un JSON, apartado de la lista de 
│                       sitios únicos
│
├── geofilter.py: clasifica cada sitio mediante geo_features() de la librería proxdecay. Calcula s_global y s_local, la proximidad 
│                   a estaciones de tren (decay de 1.415 km) y paradas de autobús (decay de 0.78 km), y asigna a cada sitio una de 
│                   las cuatro fases. Después ordena los resultados según la fase elegida por el usuario
│
├── mailer.py: herramienta para envío automático de correos. No se incluye en el proyecto público debido a implicaciones con un mal uso 
│               de ésta
│
├── translating.py: traduce las keywords positivas y negativas introducidas por el usuario mediante Google Translator, y accede a la 
                    traducción de los términos para los correos (discard_terms y max_priority) para traducirlos a los idiomas del país en 
                    el que se va a buscar. Además, crea un caché con las traducciones de las keywords para ahorrar tiempo si el usuario vuelve a introducir los mismos inputs

storage/
├── categories_generator.py: cambia el formato de las categorías a una base de datos
├── categories.db: base de datos con las categorías a seleccionar, agrupadas por campo (ui_field) y actividad (ui_activity)
├── translation_cache.db: el caché del que hablaba antes
├── universal_terms.json: traducciones ya hechas de discard_terms y max_priority a una serie de idiomas

output/ -> carpeta donde terminan los resultados de las solicitudes

main.py: unifica todas las fases en un flujo de trabajo eficaz. Incluye contadores para saber cuánto tarda cada fase. 

config.json: incluye todos los parámetros configurados de manera predeterminada, y que luego se importarán desde config.py. Para cada 
            país incluye su código ISO, idiomas, prefijo telefónico y niveles administrativos (admin_levels) con el tipo de área
.env.example: sustituto de .env, puesto que contiene información delicada (USER_EMAIL y, opcionalmente, OVERPASS_URL)
requirements.txt: archivo con todas las librerías externas utilizadas, incluida proxdecay
```

## Flujo de ejecución

```text
1. Idioma del usuario
2. País
3. Área -> se escribe un nombre (vacío = país entero), se muestra la lista enumerada de resultados (nombre y tipo de área) y se elige 
           uno. Si no hay coincidencias: "No areas with that name were found."
4. Sector -> campo (ui_field) -> actividad (ui_activity) -> una o varias categorías (p.ej. amenity=bar)
5. Keywords positivas y negativas
6. Columnas de salida y fase de proximidad:
    |--- 8a. Concentración generalizada (s_global alto, s_local alto)
    |--- 8b. Dispersión local en entorno concentrado (s_global alto, s_local bajo)
    |--- 8c. Concentración local en entorno disperso (s_global bajo, s_local alto)
    |--- 8d. Dispersión generalizada (s_global bajo, s_local bajo)
7. Extracción, scraping, clasificación con proxdecay, separación de cadenas y guardado en CSV
```

Los sitios se ordenan primero por relevancia (keywords) y, dentro de cada grupo, por lo bien que encajan con la fase elegida. Un valor se considera alto si está por encima de la mediana del área, y la cercanía a estaciones y paradas sirve como desempate.

En caso de querer utilizarlo para un test rápido, simplemente hay que copiar la estructura del proyecto, crear el .env a partir de .env.example con un email real en USER_EMAIL, instalar requirements.txt y ejecutar main.py. Hay una serie de parámetros por defecto que se pueden modificar si se desea

## Versiones de la v1

`#v1.7` -> Preparación del entorno a archivos .db y arreglo del traductor

`#v1.7.1` -> Selección del sector en la terminal por campo, actividad y categoría

`#v1.8` -> Selección por territorio: no sólo países, sino cualquier región administrativa (provincias, condados, municipios...)

`#v1.8.1` -> Clasificación de los sitios con proxdecay en cuatro fases, usando las paradas de autobús y estaciones de tren como puntos de interés

## Próximas actualizaciones

`#v2` -> MODELO WEB. HTML local el cual implemente todo el proyecto

## Limitaciones

Este proyecto presenta algunas limitaciones. Como es una herramienta nacida de una necesidad personal, no hay planes para expandirlo a otros países más allá de los ya introducidos en config.json. Esto se debe a que cada país posee no solo lenguas diferentes, sino que también presenta una división administrativa diferente, lo que aumenta la cantidad de trabajo significativamente. Si alguien quiere añadir más territorios, tiene total libertad de copiar config.json y añadir ahí las relaciones entre áreas administrativas (admin_levels), prefijos telefónicos, idiomas... 

Además:
- La API pública de Overpass limita el uso automatizado. Es necesario poner un email real en USER_EMAIL, ya que con el email genérico las consultas pueden ser rechazadas. Para un uso intensivo se recomienda una instancia propia de Overpass (OVERPASS_URL)
- La clasificación compara cada sitio con todos los demás, por lo que en áreas con miles de resultados esta fase puede tardar varios minutos




# About the project - EN

## Introduction

This tool was born from the idea of helping to gather contacts in large quantities. Its main purpose was (and still is) to find contacts to send job offers to. Of course, it can also be used for many other purposes, though that is entirely up to the user.

It should be clarified that at no point do I encourage or incite using this project as a way to spam companies or local businesses. I do not support such practices, and that is not what this tool was built for.

## V1

The project is divided into 3 main versions: v1, v2, and v3. At the moment, only v1 is operational, while v2 and v3 remain as future plans—with v2 being the next major update, which will transform the entire project structure into an `.html` file with a more user-friendly interface.

v1 is primarily focused on getting the project off the ground. v1.8.1 closes this version: all the planned features can now be performed, and the next step is the local web interface (v2).

## Structure

```text
├── api/
│   ├── __init__.py
│   └── overpass_pull.py        
├── core/
│   ├── __init__.py
│   ├── config.py               
│   ├── scraping.py             
│   ├── selection.py            
│   └── save_and_order.py       
├── utils/
│   ├── __init__.py
│   ├── chain_splitter.py       
│   ├── geofilter.py            
│   ├── mailer.py               
│   └── translating.py          
├── storage/
│   ├── categories_generator.py
│   ├── categories.db
│   ├── translation_cache.db  
│   └── universal_terms.json   
├── output/                     
├── main.py                     
├── config.json                 
├── .env.example                
└── requirements.txt
```

## How it works

```text
api/
├── overpass_pull.py: using .env and Overpass QL formatted requests, it communicates with the OpenStreetMap API. It searches for the 
                    administrative areas matching the name entered, retrieves every place of the chosen sector inside the selected 
                    area, and gets the bus stops and train stations of that same area. If the main server fails, it tries public 
                    mirror servers

core/
├── config.py: reads config.json and extracts all relevant variables for the rest of the functions.
├── scraping.py: extracts phone numbers, emails, and Instagram, Facebook, and LinkedIn links from each site that has a website using    
│               lightweight web scraping. Additionally, it performs this extraction via a multithreaded architecture, which significantly 
│               reduces execution time.
│
├── selection.py: terminal menus to choose the country, the administrative area (numbered list with the name and type of area) and 
│               the sector (field -> activity -> categories)
│
├── save_and_order.py: includes filtering functions, ordering by relevance and phase, and the function to save the results into a CSV file.

utils/
├── chain_splitter.py: reads the list of places and looks for common fields: matching email domains/endings, matching phone numbers, 
│                       same website or social media links... and groups them as a chain in a JSON file, separated from the list of 
│                       unique places.
│
├── geofilter.py: classifies each place using geo_features() from the proxdecay library. It computes s_global and s_local, the 
│                   proximity to train stations (1.415 km decay) and bus stops (0.78 km decay), and assigns each place one of the 
│                   four phases. It then orders the results according to the phase chosen by the user.
│
├── mailer.py: tool for automated email sending. It is not included in the public project due to implications regarding its 
│               potential misuse.
│
├── translating.py: translates the positive and negative keywords entered by the user via Google Translator, and accesses the 
                    translation of email terms (discard_terms and max_priority) to translate them into the languages of the country 
                    being searched. It also creates a cache with the keyword translations to save time if the user re-enters the same inputs.

storage/
├── categories_generator.py: converts the categories into a database.
├── categories.db: database with the categories to choose from, grouped by field (ui_field) and activity (ui_activity).
├── translation_cache.db: the cache mentioned above.
├── universal_terms.json: pre-made translations of discard_terms and max_priority into a set of languages.

output/ -> folder where the request results end up.

main.py: unifies all phases into an efficient workflow. Includes timers to track how long each phase takes. 

config.json: includes all default configured parameters, which are then imported from config.py. For each country it includes its 
            ISO code, languages, phone prefix and administrative levels (admin_levels) with the type of area.
.env.example: placeholder for .env, since it contains sensitive information (USER_EMAIL and, optionally, OVERPASS_URL).
requirements.txt: file containing all external libraries used, including proxdecay.
```

## Execution flow

```text
1. User language
2. Country
3. Area -> type a name (empty = whole country), the numbered list of results (name and type of area) is shown and one is chosen. 
           If there are no matches: "No areas with that name were found."
4. Sector -> field (ui_field) -> activity (ui_activity) -> one or more categories (e.g. amenity=bar)
5. Positive and negative keywords
6. Output columns and proximity phase:
    |--- 8a. Generalized concentration (high s_global, high s_local)
    |--- 8b. Local dispersion in a concentrated area (high s_global, low s_local)
    |--- 8c. Local concentration in a dispersed area (low s_global, high s_local)
    |--- 8d. Generalized dispersion (low s_global, low s_local)
7. Extraction, scraping, proxdecay classification, chain separation and saving to CSV
```

Places are ordered first by relevance (keywords) and, within each group, by how well they fit the chosen phase. A value counts as high when it is above the area's median, and proximity to stations and stops is used as a tie-breaker.

If you want to use it for a quick test, simply copy the project structure, create `.env` from `.env.example` with a real email in `USER_EMAIL`, install `requirements.txt` and run `main.py`. There is a set of default parameters that can be modified if desired.

## v1 versions

`#v1.7` -> Environment moved to .db files and translator fixed

`#v1.7.1` -> Sector selection in the terminal by field, activity and category

`#v1.8` -> Territory selection: not only countries, but any administrative region (provinces, counties, municipalities...)

`#v1.8.1` -> Place classification with proxdecay into four phases, using bus stops and train stations as points of interest

## Next updates

`#v2` -> WEB MODEL. Local HTML implementing the entire project

## Limitations

This project has some limitations. Since it is a tool born out of a personal need, there are no plans to expand it to other countries beyond those already included in `config.json`. This is because each country not only has different languages, but also different administrative divisions, which significantly increases the workload. If anyone wants to add more territories, they are completely free to copy `config.json` and add the relationships between administrative areas (`admin_levels`), phone prefixes, languages, etc.

Also:
- The public Overpass API limits automated use. A real email is needed in `USER_EMAIL`, since queries with the generic email may be rejected. For heavy use, a self-hosted Overpass instance is recommended (`OVERPASS_URL`).
- The classification compares each place with all the others, so in areas with thousands of results this phase can take several minutes.
