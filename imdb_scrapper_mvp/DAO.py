import pymysql
import os
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class MovieDAO:
    def __init__(self):
        try:
            self.conn = pymysql.connect(
                host=os.getenv("DB_HOST", "127.0.0.1"),
                port=int(os.getenv("DB_PORT", 3306)),
                user=os.getenv("DB_USER", "imdb_user"),
                password=os.getenv("DB_PASSWORD", "imdb_pass"),
                database=os.getenv("DB_NAME", "imdb"),
                charset="utf8mb4",
                cursorclass=pymysql.cursors.Cursor
            )
            self.cur = self.conn.cursor()
            self.create_tables()
            logger.info("Conexión a MySQL establecida y tablas listas.")
        except Exception as e:
            logger.error(f"Error conectando a la base de datos: {e}")
            raise

    def create_tables(self):
        try:
            self.cur.execute("""
            CREATE TABLE IF NOT EXISTS peliculas(
                id INT AUTO_INCREMENT PRIMARY KEY,
                titulo VARCHAR(255),
                anio VARCHAR(10),
                calificacion FLOAT,
                duracion INT,
                metascore INT
            )
            """)
            self.cur.execute("""
            CREATE TABLE IF NOT EXISTS actores(
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(255) UNIQUE
            )
            """)
            self.cur.execute("""
            CREATE TABLE IF NOT EXISTS peliculas_actores(
                pelicula_id INT,
                actor_id INT,
                PRIMARY KEY(pelicula_id, actor_id),
                FOREIGN KEY(pelicula_id) REFERENCES peliculas(id),
                FOREIGN KEY(actor_id) REFERENCES actores(id)
            )
            """)
            self.conn.commit()
            logger.info("Tablas verificadas/creadas correctamente.")
        except Exception as e:
            logger.error(f"Error creando tablas: {e}")
            raise

    def insert_movie(self, movie: dict):
        """Inserta una película desde un item de Scrapy (dict)"""
        try:
            self.cur.execute("""
                INSERT INTO peliculas(titulo, anio, calificacion, duracion, metascore)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                movie.get("title"),
                movie.get("year"),
                movie.get("rating"),
                movie.get("duration"),
                movie.get("metascore")
            ))
            self.conn.commit()
            movie_id = self.cur.lastrowid
            logger.info(f"Insertada película: {movie.get('title')} ({movie.get('year')}) con ID {movie_id}")
            return movie_id
        except Exception as e:
            logger.error(f"Error insertando película {movie.get('title')}: {e}")
            return None

    def insert_actor(self, actor_name: str):
        """Inserta un actor si no existe y devuelve su ID"""
        try:
            self.cur.execute("SELECT id FROM actores WHERE nombre = %s", (actor_name,))
            row = self.cur.fetchone()
            if row:
                logger.debug(f"Actor ya existía: {actor_name} (ID {row[0]})")
                return row[0]
            self.cur.execute("INSERT INTO actores(nombre) VALUES (%s)", (actor_name,))
            self.conn.commit()
            actor_id = self.cur.lastrowid
            logger.info(f"Insertado actor: {actor_name} (ID {actor_id})")
            return actor_id
        except Exception as e:
            logger.error(f"Error insertando actor {actor_name}: {e}")
            return None

    def insert_movie_actor(self, movie_id: int, actor_id: int):
        """Crea la relación N:N entre película y actor evitando duplicados"""
        try:
            self.cur.execute("""
                INSERT IGNORE INTO peliculas_actores(pelicula_id, actor_id)
                VALUES (%s, %s)
            """, (movie_id, actor_id))
            self.conn.commit()
            logger.debug(f"Relación película-actor creada: Película {movie_id}, Actor {actor_id}")
        except Exception as e:
            logger.error(f"Error creando relación Película {movie_id} - Actor {actor_id}: {e}")
