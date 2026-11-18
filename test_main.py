import csv
from main import parse_movie, save_to_csv, get_api_key, fetch_movie
import pytest
import requests

def test_parse_movie():
    fake_data = {
            'Title': 'Troy',
            'Year': '2004',
            'Director': 'Wolfgang Petersen',
            'Genre': 'Action, Adventure',
            'imdbRating': '7.3',
            'Runtime': '163 min',
            'Rated': 'R'
        }

    assert parse_movie(fake_data) == {
        'title': 'Troy',
        'year': '2004',
        'director': 'Wolfgang Petersen',
        'genre': 'Action, Adventure',
        'imdb_rating': '7.3',
        'runtime': '163 min',
}

def test_save_to_csv(tmp_path):
    file_path = tmp_path/"test_movies_file.csv"

    fake_data = {
            'title': 'Troy',
            'year': '2004',
            'director': 'Wolfgang Petersen',
            'genre': 'Action, Adventure',
            'imdb_rating': '7.3',
            'runtime': '163 min',
        }

    save_to_csv(fake_data, file_path)
    save_to_csv(fake_data, file_path)

    assert file_path.exists()

    with open(file_path, 'r', newline='') as csvfile:
         reader = csv.DictReader(csvfile)

         data_list = list(reader)

    assert len(data_list) == 2
    assert data_list[0] == fake_data
    assert data_list[1] == fake_data

def test_get_api_key(monkeypatch):
    monkeypatch.setenv("OMDB_API_KEY", "fake_key")
    api_key = get_api_key()

    assert api_key == "fake_key"

def test_get_api_key_missing(monkeypatch):
    monkeypatch.setenv("OMDB_API_KEY", "")

    with pytest.raises(ValueError):
        get_api_key()

class FakeOMDbSuccessResponse:
    def json(self):
        return {
            "Title": "The Matrix",
            "Year": "1999",
            "imdbID": "tt0133093",
            "Response": "True"
        }

def fake_get(*args, **kwargs):
        return FakeOMDbSuccessResponse()


def test_fetch_movie(monkeypatch):
    monkeypatch.setattr(requests, "get", fake_get)

    movie = fetch_movie("title", "fake_key")

    assert movie == {
            "Title": "The Matrix",
            "Year": "1999",
            "imdbID": "tt0133093",
            "Response": "True"
            }

class FakeOMDbNotFoundResponse:
    def json(self):
        return {
            "Response": "False",
            "Error" : "Movie not found!"
        }

def fake_get_not_found(*args, **kwargs):
        return FakeOMDbNotFoundResponse()

def test_fetch_movie_not_found(monkeypatch):
    monkeypatch.setattr(requests, "get", fake_get_not_found)

    with pytest.raises(ValueError, match="not found!"):
        fetch_movie("title", "fake_key")
