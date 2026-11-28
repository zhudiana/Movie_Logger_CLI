# MovieLogger

#### Description:

MovieLog is a command-line tool, written in Python, that builds a personal movie database one title at a time. You give it the name of a movie, it looks the movie up in the OMDb API, keeps the six details I care about (title, year, director, genre, IMDb rating and runtime), and appends them as a new row to a CSV file. Run it ten times with ten titles and you have a spreadsheet-ready list of ten movies.

I built it as my final project for CS50's Introduction to Programming with Python. It brings together three skills I wanted to practice together: pulling data from a web API and writing it to a CSV, building a command-line interface with `argparse`, and loading secrets from a `.env` file while handling errors cleanly.

## How to use it

1. Get a free API key from [omdbapi.com](https://www.omdbapi.com).
2. Create a file named `.env` in the project folder containing `OMDB_API_KEY=your_key_here`.
3. Install the dependencies with `pip install -r requirements.txt`.
4. Run the program:

```
python project.py Troy
python project.py The Matrix
python project.py Inception --file_name my_list.csv
```

The title can be several words long and does not need quotes. By default the rows go into `movies.csv`; the optional `--file_name` flag chooses a different file.

## Files

**project.py** contains the program. It has a `main` function and four other functions, each with one job:

- `get_api_key()` loads the `.env` file and returns the value of `OMDB_API_KEY`. If the key is missing or empty, it raises a `ValueError` with a clear message.
- `fetch_movie(title, api_key)` sends the request to OMDb over HTTPS with a 10-second timeout and returns the response as a dictionary. OMDb answers "movie not found" and "invalid API key" with a `"Response": "False"` field and an `"Error"` message, so the function raises a `ValueError` carrying OMDb's own message.
- `parse_movie(data)` takes OMDb's large dictionary and returns a smaller one with only my six fields, using lowercase key names.
- `save_to_csv(movie, filename)` appends the movie as a row using `csv.DictWriter`. It checks whether the file already exists before opening it, and writes the header row only when the file is new.
- `main()` reads the command-line arguments, calls the four functions in order, and turns errors into short messages.

**test_project.py** contains pytest tests, at least one for each function other than `main`. The tests never use the internet or my real key.

**requirements.txt** lists the libraries needed to run the project: `requests`, `python-dotenv` and `pytest`.

**.env** (not included in the project) holds the secret API key. It is listed in `.gitignore` so it is never committed.

## Design choices

**Separating the functions.** I kept fetching, parsing and saving apart so that each one could be tested alone. `parse_movie` in particular needs no internet or file, so a test can hand it a made-up dictionary and check the result.

**One kind of error for expected failures.** A missing key and a movie that is not found are both reported by raising `ValueError`, and `main` catches it and exits with the message. This keeps `main` simple, and the user never sees a traceback.

**Network errors print my own message.** When I deliberately broke the URL, I noticed that the library's error text included the full request URL, which contains the API key. Printing that would leak the key into terminals, logs and screenshots. So `main` catches `requests.exceptions.RequestException` separately and prints a fixed sentence instead of the library's message.

**Multi-word titles.** The title argument uses `nargs="+"` so that `The Matrix` works without quotes. I chose `+` rather than `*` so that running the program with no title gives a clear error from `argparse` instead of an empty search. `main` then joins the words with a space before calling `fetch_movie`, so that function always receives a single string.

**Append mode with a header check.** Opening the file in append mode keeps earlier rows safe, but it would write the header again on every run. Checking whether the file exists first solves that.

**Testing without the internet.** In the tests, `tmp_path` provides a temporary folder so my real `movies.csv` is never touched, and `monkeypatch` replaces `requests.get` with a fake that returns a made-up response. This tests both the success case and the "movie not found" case. Because `load_dotenv()` does not overwrite variables that already exist, the missing-key test sets the variable to an empty string instead of deleting it.

## Possible improvements

The program does not yet check whether a movie is already in the CSV, so running it twice with the same title adds the row twice. It also writes OMDb's `N/A` values as they are. Handling duplicates and missing values would be good next steps.
