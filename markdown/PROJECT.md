# Project

Django-link-archive — a self-hosted personal link archive, RSS reader, and bookmark manager.

Version: 2.26.9 (pyproject.toml)
License: GPL3
Python: ^3.10
Django: ^5.2


## Package manager

Poetry. Dev dependencies: black, py-spy.


## Runtime dependencies

- Django ^5.2
- django-user-agents ^0.4.0
- pymemcache ^4.0.0
- python-dateutil ^2.8.2
- yt-dlp ^2026.8.19 — YouTube download via yt-dlp
- waybackpy ^3.0.6 — Wayback Machine (archive.org) integration
- sqlalchemy ^2.0.38 — used by analysis/search tooling (alchemysearch.py)
- tldextract ^5.1.2 — domain/TLD parsing
- sympy ^1.14.0
- spacy 3.7.5 — NLP keyword analysis
- url-cleaner 0.1.5 — tracking parameter removal
- linkarchivetools ^1.0.19 — shared archive utilities (webtoolkit layer)
- psycopg2-binary — PostgreSQL driver
- psutil — process/memory monitoring
- requests ^2.32.3
- pytz ^2024.2
- beautifulsoup4 ^4.13.3
- cryptography ^45.0.3


## Django apps

Single app: rsshistory (app label: LinkDatabase, configured in rsshistory/apps.py).
Mounted under: /rsshistory/ in linklibrary/urls.py.


## Directory layout

    linklibrary/          Django project root (settings, wsgi, urls)
    rsshistory/
      models/             ORM models
      controllers/        Business logic, builders, updaters
      viewspkg/           View functions and class-based views, grouped by domain
      pluginsources/      Source-type plugins (RSS, JSON, email, Spotify, HN, etc.)
      pluginurl/          URL handler and entry-URL interface
      serializers/        Import/export logic (JSON, OPML)
      services/           Git export, web archive interactions
      templates/          Django HTML templates + embedded JS
      static/             JS (webtoolkit.js), CSS
      tests/              Test suite using FakeInternetTestCase
    utils/                Standalone utilities (dateutils, omnisearch, sqlmodel, etc.)
    markdown/             Developer reference documentation (this directory)
    docker/               Dockerfile, docker-compose, entrypoint
    analysis/             Data analysis scripts


## Configuration

Main config model: ConfigurationEntry (rsshistory/models/system.py).
Loaded via Configuration singleton (rsshistory/configuration.py).

Settings templates available:
- linklibrary/settings_template_sqlite.py
- linklibrary/settings_template_sqlite_celery.py
- linklibrary/settings_template_postgres.py
- linklibrary/settings_template_postgres_celery.py

Key env / settings fields (set in settings.py):
- DATABASES — SQLite default; PostgreSQL supported
- CACHES — memcache supported (pymemcache)
- Celery optional: linklibrary/__init__celery.py, celery_example.py

Remote crawling server location is stored in ConfigurationEntry.remote_webtools_server_location
(defaults to https://127.0.0.1:3000 when empty).


## Running tests

Run the test suite via the Makefile:

    make test                                  # Full test suite with --parallel (wall clock ~35s, down from 245s baseline)
    make test-module MODULE=test_entrydatabuilder  # Single module run (test execution ~0.4s)

Or directly using `manage.py`:

    poetry run python manage.py test rsshistory.tests --parallel
    poetry run python manage.py test rsshistory.tests.<module_name>

Diagnostic fake-request logging:
- Pass `FAKE_INTERNET_DEBUG=1` to enable verbose request logging from `FakeInternetTestCase`:
  `FAKE_INTERNET_DEBUG=1 make test-module MODULE=test_entrydatabuilder`

Test infrastructure: `rsshistory/tests/fakeinternet.py`
- `FakeInternetTestCase` — base class providing in-memory SQLite database setup via `setUpTestData`, `setUp` reset of `MockRequestCounter`, and stubbed `AppLogging.cleanup_overflow`.
- `MockRequestCounter` — class-level request counter + history for asserting HTTP calls.


## Testing conventions

- **Parallel Safety & Process Isolation**:
  - Tests run in parallel worker processes by default via Django's `--parallel` flag.
  - Test case instances are serialized and pickled across processes by Python's `multiprocessing`.
  - **Never assign unpicklable resources to `self`**: Do not attach process handles (e.g. `psutil.Process`), locks/semaphores (`_thread.RLock`), active threads, sockets, or open file objects to `TestCase` instance attributes. Retrieve them on demand or calculate values locally.
- **Threshold & Overflow Values**:
  - When testing threshold, capacity, or overflow limits (e.g., search history retention, log retention, cleanup loops), **temporarily lower the threshold value to 10** in `setUp()` or in the test body (`c.config_entry.<limit_field> = 10`).
  - **Never loop against production-scale thresholds** (e.g. 700+ or 2000+ items). Doing so causes excessive database roundtrips, disk/memory pressure, and turns sub-second tests into multi-minute bottlenecks.
- **Fixture Re-use with `setUpTestData`**:
  - Immutable test data (e.g. baseline `ConfigurationEntry`, `SearchView`, standard `EntryRules`) must be created once per test class in `@classmethod setUpTestData(cls)` rather than recreated in `setUp()`.
  - Mutable per-test state should be fetched from the database in `setUp()`, relying on Django's per-test transaction rollback.
- **Subclass Invariants**:
  - Subclasses of `FakeInternetTestCase` that override `setUp()` **must call `super().setUp()`** at the beginning to properly reset `MockRequestCounter` and sync process-local configuration.
- **Standard Tooling & Dependencies**:
  - Rely on standard library and existing dependencies; do not add unnecessary third-party packages for test runners or assertions.


## Code conventions

- Entry* — links / individual archive items.
- Source* — content sources (RSS feeds, email, etc.).
- Never use .all() unless necessary; prefer .exists() over .count() for boolean checks.
- Use timezone.now(), not datetime.now().
- Process large datasets in batches.
- Services (Git, Web Archive) live under services/.
- Data serialization logic lives under serializers/.
- Job-queue oriented: heavy work is dispatched as BackgroundJob records.
