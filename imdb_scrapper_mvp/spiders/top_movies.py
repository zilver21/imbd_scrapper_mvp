import scrapy
import json
import requests
from bs4 import BeautifulSoup
from imdb_scrapper_mvp.factories import MovieFactory
import re

class TopMoviesSpider(scrapy.Spider):
    name = "top_movies"
    allowed_domains = ["imdb.com"]
    start_urls = ["https://www.imdb.com/chart/top/"]

    # -------------------------------
    # Función auxiliar 1: Metascore y Duración (BS4)
    # Con esta función hacemos el proyecto híbrido entre scrapy/BS
    # Hecha para cubrir 2 casos, 
    #  - tomar el Metascore, ya que es formado por JS y no lo encontramos en el html que scrapy obtiene
    #  - obtener la duración de la vista de detalle (por requerimiento escrito)
    # -------------------------------
    def parse_bs_detail(self, url):
        """Usa Requests + BS4 para extraer metascore y duración en minutos"""
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        }
        result = {"metascore": None, "duration": None}

        r = requests.get(url, headers=headers)
        if r.status_code != 200:
            return result

        soup = BeautifulSoup(r.text, "html.parser")

        # Metascore
        meta_span = soup.select_one("span.metacritic-score-box")
        if meta_span:
            try:
                result["metascore"] = int(meta_span.text.strip())
            except:
                result["metascore"] = None

        # Duración (en minutos) robusta
        duration_tag = soup.select_one("li[data-testid='title-techspec_runtime']")
        if duration_tag:
            result["duration"] = self.parse_duration(duration_tag)

        return result

    # -------------------------------
    # Función auxiliar parse duration:
    # convierte el formato "runtime1hour35minutes" a solo minutos (95)
    # -------------------------------
    def parse_duration(self, duration_tag):
        duration_text = duration_tag.get_text(strip=True).lower()
        # Normalizar: quitar "runtime", convertir a formato h/m
        duration_text = re.sub(r"runtime", "", duration_text)
        duration_text = duration_text.replace("hours", "hour").replace("minutes", "minute")
        duration_text = duration_text.replace("hour", "h ").replace("minute", "m ")
        duration_text = duration_text.strip()

        hours = 0
        minutes = 0
        parts = duration_text.split()
        for p in parts:
            if "h" in p:
                try:
                    hours = int(p.replace("h", "").strip())
                except:
                    hours = 0
            elif "m" in p:
                try:
                    minutes = int(p.replace("m", "").strip())
                except:
                    minutes = 0
        return hours * 60 + minutes

    # -------------------------------
    # Función auxiliar 2: Año y Actores desde Scrapy (JSON/HTML)
    # -------------------------------
    def parse_ld_json(self, response):
        """Extrae año y actores principales desde JSON y HTML estático"""
        year = None
        actors = []

        # Año desde JSON embebido
        ld_json = response.css('script[type="application/ld+json"]::text').get()
        if ld_json:
            data = json.loads(ld_json)
            year = data.get("datePublished", "")[:4]

        # Actores principales (máximo 3)
        actors = response.css("a[data-testid='title-cast-item__actor']::text").getall()[:3]

        return {"year": year, "actors": actors}

    # -------------------------------
    # Parse principal (lista)
    # -------------------------------
    def parse(self, response):
        # Extraer JSON de la lista
        ld_json = response.css('script[type="application/ld+json"]::text').get()
        data = json.loads(ld_json)
        movies = data.get("itemListElement", [])[:50]  # Solo 50 para el MVP

        self.logger.info(f"Películas detectadas: {len(movies)}")

        for movie in movies:
            item = movie.get("item", {})
            url = item.get("url")
            title = item.get("name")
            rating = item.get("aggregateRating", {}).get("ratingValue")

            # Pasamos solo los datos base
            yield response.follow(url, callback=self.parse_detail, meta={
                "title": title,
                "rating": rating,
                "url": url
            })

    # -------------------------------
    # Parse detalle
    # Hereda algunos campos enviados desde la lista principal, y añade otros campos como:
    # - año y actores (con el mismo response)
    # - metascore y dureción (con BS)
    # -------------------------------
    def parse_detail(self, response):
        title = response.meta["title"]
        rating = response.meta["rating"]
        url = response.meta["url"]

        # Año y actores desde HTML/JSON de Scrapy
        ld_data = self.parse_ld_json(response)

        # Metascore y duración con BS4
        bs_data = self.parse_bs_detail(url)

        # Item final combinando los diccionarios
        movie = MovieFactory.create_movie(
            title=title,
            year=ld_data["year"],
            rating=rating,
            duration=bs_data["duration"],
            metascore=bs_data["metascore"],
            actors=ld_data["actors"]
        )
        yield movie.__dict__   # Regresa dict para flujo de pipeline
