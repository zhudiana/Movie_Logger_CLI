import os
from dotenv import load_dotenv
import requests
import sys
import csv
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--file_name', default='movies.csv')
    parser.add_argument('movie_title', nargs="+")
    args = parser.parse_args()
    joined_movie_title = " ".join(args.movie_title)
    try:
        api_key = get_api_key()
        movie = parse_movie(fetch_movie(joined_movie_title, api_key))
        save_to_csv(movie, args.file_name)
    except ValueError as e:
        sys.exit(e)
    except requests.exceptions.RequestException:
        sys.exit("Could not reach the movie service. Check your internet connection and try again.")

def get_api_key():
    load_dotenv()
    api_key = os.getenv("OMDB_API_KEY")
    if not api_key:
        raise ValueError("Missing OMDB_API_KEY.")
    return api_key

def fetch_movie(title, api_key):
    omdb_api_url = "https://www.omdbapi.com"
    response = requests.get(omdb_api_url, params={"t": title, "apikey": api_key}, timeout=10).json()
    if response['Response'] == "False":
        raise ValueError(response['Error'])
    return response

def parse_movie(data):
    movie = {
        'title': data['Title'],
        'year': data['Year'],
        'director': data['Director'],
        'genre': data['Genre'],
        'imdb_rating': data['imdbRating'],
        'runtime': data['Runtime'],
    }

    return movie

def save_to_csv(movie, filename):
    file_exists = os.path.exists(filename)
    with open(filename, 'a', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=movie.keys())
        if not file_exists:
            writer.writeheader()

        writer.writerow(movie)

if __name__ == "__main__":
    main()
