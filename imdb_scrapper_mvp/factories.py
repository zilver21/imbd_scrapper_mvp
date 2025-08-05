from .items import MovieItem

class MovieFactory:
    @staticmethod
    def create_movie(title, year, rating, duration, metascore, actors):
        """Crea un objeto MovieItem desde los datos del spider"""
        return MovieItem(
            title=title,
            year=year,
            rating=float(rating) if rating else None,
            duration=duration,
            metascore=metascore,
            actors=actors
        )
