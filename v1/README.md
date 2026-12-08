# Acerca del proyecto - ES

## Introducción

Esta herramienta nació a partir de la idea de una ayuda para conseguir contactos en gran cantidad. El uso principal era (y sigue siendo) el encontrar contactos a los que proponer ofertas de trabajo. Por supuesto, también puede ser usado para otras muchas funciones, aunque eso ya depende del usuario.

Cabe aclarar que en ningún momento animo ni incito a utilizar este proyecto como manera de spam para las compañías o locales. No apoyo ese tipo de prácticas y no fue para lo que fue construida esta herramienta.

## V1

El proyecto se divide en 3 versiones principales: v1, v2 y v3. De momento, sólamente la v1 está bajo funcionamiento, mientras que la v2 y la v3 quedan como planes a futuros, siendo la v2 la próxima gran actualización, la cual transformará toda la estructura del proyecto en un .html con una interfaz más agradable para el usuario. 

La v1 se encarga principalmente de poner el proyecto a dar sus primeros pasos. La idea es que termine con las actualizaciones en esta versión una vez se puedan realizar todas las acciones que hay planeadas por implementar. 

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
├── overpass_pull.py: mediante .env ,el link para la API de OpenStreetMap y una solicitud en formato Overpass QL consigue la lista con  
                    todos los sitios registrados en el mapa para ese área en concreto. 

core/
├── config.py: lee config.json, y extrae todas las variables relevantes para el resto de funciones
├── scraping.py: extrae número de teléfono, correo, y links de Instagram, Facebook y Linkedin de cada sitio con web mediante un web    
│               scraping ligero. Además, hace esta extracción mediante una arquitectura multihilo, lo que permite reducir el tiempo de 
│               manera significativa
│
├── save_and_order.py: incluye funciones de filtrado y la función de guardado de los resultados en un CSV

utils/
├── chain_splitter.py: lee la lista de sitios y busca campos en común: terminaciones de correo iguales, números de teléforo que 
│                       coinciden, mismos links de web o redes sociales... y los agrupa como cadena en un JSON, apartado de la lista de 
│                       sitios únicos
│
├── geofilter.py: un archivo el cual hace el cálculo de Haversine para cada sitio respecto a todos, y mediante una función (s_score)
│                   establece cómo de aislado está del resto de lugares 
│
├── mailer.py: herramienta para envío automático de correos. No se incluye en el proyecto público debido a implicaciones con un mal uso 
│               de ésta
│
├── translating.py: traduce las keywords positivas y negativas introducidas por el usuario mediante Google Translator, y accede a la 
                    traducción de los términos para los correos (discard_terms y max_priority) para traducirlos a los idiomas del país en 
                    el que se va a buscar. Además, crea un caché con las traducciones de las keywords para ahorrar tiempo si el usuario vuelve a introducir los mismos inputs

storage/
├── categories_generator.py: cambia el formato de las categorías a una base de datos
├── categories.db: base de datos con las categorías a seleccionar
├── translation_cache.db: el caché del que hablaba antes
├── universal_terms.json: traducciones ya hechas de discard_terms y max_priority a una serie de idiomas

output/ -> carpeta donde terminan los resultados de las solicitudes

main.py: unifica todas las fases en un flujo de trabajo eficaz. Incluye contadores para saber cuánto tarda cada fase. 

config.json: incluye todos los parámetros configurados de manera predeterminada, y que luego se importarán desde config.py
.env.example: sustituto de .env, puesto que contiene información delicada
requirements.txt: archivo con todas las librerías externas utilizadas
```

En caso de querer utilizarlo para un test rápido, simplemente hay que copiar la estructura del proyecto y ejecutar main.py. Hay una serie de parámetros por defecto que se pueden modificar si se desea

## Próximas actualizaciones

`#v1.7` -> Introducción de la parametrización de categorías (supermercados, hoteles, alfarerías, ...)

`#v1.8` -> Introducción a la selección por territorio. Esta selección no sólo sería de países, sino de cualquier región administrativa: provincias, condados, municipios ...

`#v1.9` -> Interfaz multilenguaje, la cual se adapta al idioma del usuario

`#v2` -> MODELO WEB. HTML local el cual implemente todo el proyecto

## Limitaciones

Este proyecto presenta algunas limitaciones. Como es una herramienta nacida de una necesidad personal, no hay planes para expandirlo a otros países más allá de los ya introducidos en config.json. Esto se debe a que cada país posee no solo lenguas diferentes, sino que también presenta una división administrativa diferente, lo que aumenta la cantidad de trabajo significativamente. Si alguien quiere añadir más territorios, tiene total libertad de copiar las bases de datos* y añadir ahí las relaciones entre áreas administrativas, prefijos telefónicos, idiomas... 

*\*de momento no existen las bases de datos sobre las áreas: son una implementación a futuro que se realizará en la v1.8*




# About the project - EN

## Introduction

This tool was born from the idea of helping to gather contacts in large quantities. Its main purpose was (and still is) to find contacts to send job offers to. Of course, it can also be used for many other purposes, though that is entirely up to the user.

It should be clarified that at no point do I encourage or incite using this project as a way to spam companies or local businesses. I do not support such practices, and that is not what this tool was built for.

## V1

The project is divided into 3 main versions: v1, v2, and v3. At the moment, only v1 is operational, while v2 and v3 remain as future plans—with v2 being the next major update, which will transform the entire project structure into an `.html` file with a more user-friendly interface.

v1 is primarily focused on getting the project off the ground. The idea is to wrap up updates for this version once all the planned features have been implemented.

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
│   ├── mailer.py               
│   └── translating.py          
├── storage/
│   ├── translation_cache.json  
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
├── overpass_pull.py: using .env, the OpenStreetMap API link, and an Overpass QL formatted request, it retrieves the list of 
                    all places registered on the map for that specific area. 

core/
├── config.py: reads config.json and extracts all relevant variables for the rest of the functions.
├── scraping.py: extracts phone numbers, emails, and Instagram, Facebook, and LinkedIn links from each site that has a website using    
│               lightweight web scraping. Additionally, it performs this extraction via a multithreaded architecture, which significantly 
│               reduces execution time.
│
├── save_and_order.py: includes filtering functions and the function to save the results into a CSV file.

utils/
├── chain_splitter.py: reads the list of places and looks for common fields: matching email domains/endings, matching phone numbers, 
│                       same website or social media links... and groups them as a chain in a JSON file, separated from the list of 
│                       unique places.
│
├── geofilter.py: a file that performs the Haversine calculation for each place relative to all others, and via a function (s_score)
│                   determines how isolated it is from the rest of the locations. 
│
├── mailer.py: tool for automated email sending. It is not included in the public project due to implications regarding its 
│               potential misuse.
│
├── translating.py: translates the positive and negative keywords entered by the user via Google Translator, and accesses the 
                    translation of email terms (discard_terms and max_priority) to translate them into the languages of the country 
                    being searched. It also creates a cache with the keyword translations to save time if the user re-enters the same inputs.

storage/
├── translation_cache.json: the cache mentioned above.
├── universal_terms.json: pre-made translations of discard_terms and max_priority into a set of languages.

output/ -> folder where the request results end up.

main.py: unifies all phases into an efficient workflow. Includes timers to track how long each phase takes. 

config.json: includes all default configured parameters, which are then imported from config.py.
.env.example: placeholder for .env, since it contains sensitive information.
requirements.txt: file containing all external libraries used.
```

If you want to use it for a quick test, simply copy the project structure and run `main.py`. There is a set of default parameters that can be modified if desired.

## Next updates

`#v1.7` -> Introduction of category parameterization (supermarkets, hotels, potteries, ...)

`#v1.8` -> Introduction of territory selection. This selection will cover not only countries, but any administrative region: provinces, counties, municipalities...

`#v1.9` -> Multi-language interface that adapts to the user's language

`#v2` -> WEB MODEL. Local HTML implementing the entire project

## Limitations

This project has some limitations. Since it is a tool born out of a personal need, there are no plans to expand it to other countries beyond those already included in `config.json`. This is because each country not only has different languages, but also different administrative divisions, which significantly increases the workload. If anyone wants to add more territories, they are completely free to copy the databases* and add the relationships between administrative areas, phone prefixes, languages, etc.

*\*currently, the area databases do not exist: they are a future implementation to be rolled out in v1.8*