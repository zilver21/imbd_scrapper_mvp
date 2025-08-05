from imdb_scrapper_mvp.DAO import MovieDAO

class ImdbPipeline:
    def __init__(self):
        self.dao = MovieDAO()

    def process_item(self, item, spider):
        # Asegurarnos que actors sea lista de strings
        actors = item.get("actors", [])
        if isinstance(actors, str):
            actors = [actor.strip() for actor in actors.split(",")]
        elif isinstance(actors, list):
            actors = [str(actor).strip() for actor in actors]
        else:
            actors = []

        # Insertar película
        movie_id = self.dao.insert_movie(item)

        # Insertar actores y la relación N:N
        for actor_name in actors:
            actor_id = self.dao.insert_actor(actor_name)
            self.dao.insert_movie_actor(movie_id, actor_id)

        return item
