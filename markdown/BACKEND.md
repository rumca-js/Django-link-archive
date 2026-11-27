# Backend

Business logic lives in rsshistory/controllers/ and rsshistory/pluginsources/.


## Entry lifecycle

EntryDataBuilder (controllers/entrydatabuilder.py)
- Main entry point for creating entries from raw props or a raw URL.
- build_from_props() — validates, normalises URL (strips slash, lowercases scheme/host,
  rejects IPs when disabled, checks length, checks EntryRules, checks status_code),
  creates LinkDataController record, dispatches post-creation jobs.
- build_from_link() — fetches page via RemoteServer, then delegates to build_from_props().
- build_simple() — creates a bare entry with no date or ratings.
- build() — convenience wrapper.
- Acceptance rules checked in order: URL rules, domain rules, content/title rules,
  ConfigurationEntry flags (accept_non_domain_links, accept_domain_links, accept_ip_links).

EntryWrapper (controllers/entrywrapper.py)
- Wraps an entry record; provides higher-level operations (bookmark, vote, etc.).

EntryUpdater (controllers/entryupdater.py)
- Updates an existing entry's data from the network.
- reset_data() — full re-fetch and replace.
- reset_local_data() — recalculates derived fields (page_rating) without network.

EntriesUpdater (controllers/entryupdater.py)
- Batch updater, iterates entries needing refresh.

EntriesCleanup / EntryCleanup / EntriesCleanupAndUpdate (controllers/entrycleanup.py)
- Removes stale entries, enforces archive limits, moves entries to archive.

EntryContentsCrawler / EntryPageCrawler (controllers/entriesutils.py)
- Low-level crawl helpers used by EntryUpdater.


## Source processing

SourceDataController (controllers/sources.py)
- Manages source records, triggers process-source background jobs.

SourceDataBuilder (controllers/sources.py)
- Creates source records from raw data.

Source plugins (pluginsources/):
- sourceplugininterface.py — base interface
- sourceurlinterface.py — URL-based source base
- sourcegenericplugin.py — generic HTTP fetch
- sourcerssplugin.py — RSS/Atom parsing (uses rssparserplugin.py)
- sourcejsonplugin.py — JSON feed parsing
- emailsourceplugin.py — IMAP email source
- hackernewsparserplugin.py — HN-specific parser
- codeprojectplugin.py, tvn24plugin.py — site-specific scrapers
- spotifyplugin.py — Spotify (browser-required)
- sourcecontrollerbuilder.py — selects the correct plugin for a source


## URL handling

pluginurl/urlhandler.py — UrlHandler, routes a URL to the right handler strategy.
pluginurl/entryurlinterface.py — per-URL-type interface (YouTube, etc.).


## Background job processing

BackgroundJobController (controllers/backgroundjob.py)
- Dequeues and dispatches jobs from the BackgroundJob table.

Thread processors:
- threadhandlers.py / threadprocessors.py — OS-thread workers that consume the job queue.
- tasks.py — Celery task wrappers (optional; Celery is not required).


## Entry rules

EntryRules (models/entryrules.py) — configurable accept/reject rules checked by EntryDataBuilder.
common_initialize_entry_rules() — seeds default rules.
Fields: trigger_rule_url (URL pattern), trigger_text (title/description substring), block flag.


## Export / import

serializers/entriesexporter.py — JSON export of entries.
exporter.py, importer.py, backup.py — top-level CLI helpers.
DataExport model drives scheduled export jobs (write-daily-data, write-year-data, etc.).


## Search

utils/omnisearch.py — multi-backend search abstraction.
utils/alchemysearch.py — SQLAlchemy full-text search.
controllers/searchengines.py — 40+ SearchEngine subclasses (Wikipedia, DDG, Bing, Google,
  YouTube, Reddit, GitHub, Archive.org, etc.) used to build redirect search URLs.
SearchView model — saved named searches with display priority.


## Crawling architecture

Three-tier:
1. Django app — dispatches BackgroundJob records.
2. Background thread (threadprocessors.py) — dequeues and executes jobs.
3. Optional remote crawling server (webtoolkit RemoteServer) — handles JS-heavy pages.
   Location configured via ConfigurationEntry.remote_webtools_server_location.

RemoteServer methods patched in tests via FakeInternetTestCase.disable_web_pages().
