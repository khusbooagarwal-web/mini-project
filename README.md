# Media Review CLI

A command-line application for reviewing movies, web shows, and songs.

## Planned stack

- Python
- PostgreSQL
- Redis
- pytest

The application features and setup instructions will be added as we build and test each part.
python media_review.py --bulk-review reviews.csv 4
The header is optional. Quote comments containing commas.

```csv
media_id,rating,comment
12,5,"Great, worth watching"
python media_review.py --bulk-review reviews.csv 4


Next, verify the app can read from PostgreSQL:

```powershell
python .\media_review.py --list