# Scrapy IMDB MVP

Proyecto de scraping que obtiene información del **Top 250 de IMDb** y la almacena en **MySQL** con una relación **N:N para actores**.  
Además, genera un **CSV paralelo** con los mismos datos.

---

## 🚀 Funcionalidades

- Scrapea:
  - **Título**
  - **Año**
  - **Duración (minutos)**
  - **Rating**
  - **Metascore**
  - **3 actores principales**
- Guarda los datos en **MySQL** con:
  - Tabla `peliculas`
  - Tabla `actores`
  - Tabla `peliculas_actores` (relación N:N)
- Exporta automáticamente un **CSV** en `data/output.csv`
- **Logging dual**:
  - Consola → INFO y WARNING
  - Archivo `logs/scrapy.log` → INFO + DEBUG + ERROR
- **Manejo de errores**:
  - Validación de campos críticos antes de insertar
  - `try-except` en parsing y DB
  - Retries automáticos y backoff aleatorio

---

## 📦 Instalación

1️⃣ **Clonar o descargar el proyecto**  
2️⃣ **Crear entorno virtual e instalar dependencias**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3️⃣ **Configurar variables de entorno en `.env`**

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=imdb_user
DB_PASSWORD=imdb_pass
DB_NAME=imdb
```

4️⃣ **Ejecutar el spider**

```bash
scrapy crawl top_movies
```

Los datos se insertarán en **MySQL** y se generará `data/output.csv`.

---

## 🔍 Consultar datos en MySQL

Query de ejemplo para ver **películas con actores concatenados**:

```sql
SELECT p.titulo,
       GROUP_CONCAT(a.nombre ORDER BY a.nombre SEPARATOR ', ') AS actores
FROM peliculas p
JOIN peliculas_actores pa ON p.id = pa.pelicula_id
JOIN actores a ON pa.actor_id = a.id
GROUP BY p.id
ORDER BY p.id
LIMIT 20;
```

---

## 📂 Estructura del proyecto

```
scrapy_imdb_mvp/
├── imdb_scrapper_mvp/
│   ├── spiders/
│   │   └── top_movies.py
│   ├── pipelines.py
│   ├── DAO.py
│   ├── factories.py
│   ├── items.py
│   ├── middlewares.py
│   ├── logs/
│   │   └── scrapy.log
│   └── settings.py
├── data/
│   └── output.csv
├── sql_folder/
│   └── sql_batch.sql
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🏆 Notas finales

- Este proyecto está diseñado para ser un MVP 
- Demuestra:
  - Manejo de Scrapy con BS4
  - Persistencia en MySQL
  - Relaciones N:N
  - Exportación a CSV
  - Logging y manejo de errores
  - Patrones de diseño DAO y Factory
  - SQL con creación de tablas y consultas requeridas

