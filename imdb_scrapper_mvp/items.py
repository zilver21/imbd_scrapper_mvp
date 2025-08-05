from dataclasses import dataclass

@dataclass
class MovieItem:
    title: str
    year: str
    rating: float
    duration: int
    metascore: int
    actors: list
