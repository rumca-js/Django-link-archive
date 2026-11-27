# Schema

ORM definitions live in rsshistory/models/. All models use Django ORM.


## Entries

File: rsshistory/models/entries.py

- BaseLinkDataModel — abstract base with all link fields (link, title, description, language,
  thumbnail, date_published, page_rating, page_rating_contents, page_rating_votes,
  page_rating_visits, status_code, bookmarked, etc.)
- BaseLinkDataController(BaseLinkDataModel) — adds query/controller methods
- LinkDataModel(BaseLinkDataController) — concrete active entries table
- ArchiveLinkDataModel(BaseLinkDataController) — concrete archive table

Controllers wrapping these models:
- LinkDataController (rsshistory/controllers/entries.py)
- ArchiveLinkDataController (rsshistory/controllers/entries.py)


## Sources

File: rsshistory/models/sources.py

- SourceCategories — top-level category labels
- SourceSubCategories — sub-category labels
- SourceDataModel — RSS/JSON/email source definition (url, title, category, fetch interval,
  source type, enabled flag, etc.)
- SourceOperationalData — per-source operational state (last fetch time, error count, etc.)

Controller: SourceDataController (rsshistory/controllers/sources.py)


## Background jobs

File: rsshistory/models/backgroundjob.py

- BackgroundJob — job queue record. Job types (string constants on BackgroundJobController):
  process-source, link-add, link-save, link-update-data, link-reset-data,
  link-reset-local-data, link-social-data, link-download, download-music, download-video,
  download-file, link-scan, source-add, move-to-archive, write-daily-data, write-year-data,
  write-notime-data, write-topic-data, import-daily-data, import-bookmarks, import-sources,
  import-instance, import-from-files, export-data, cleanup, truncate-table, remove,
  check-domains, run-rule, initialize, initialize-block-list, refresh, reset-user-data
- BackgroundJobHistory — completed job log

Controller: BackgroundJobController (rsshistory/controllers/backgroundjob.py)


## User actions

File: rsshistory/models/useractions.py

- UserTags — per-user tags on entries
- EntryCompactedTags, UserCompactedTags, CompactedTags — compacted tag aggregates
- UserVotes — per-user votes on entries
- UserComments — per-user comments on entries
- UserBookmarks — per-user bookmarks


## User history

File: rsshistory/models/userhistory.py

- UserSearchHistory — recent search queries per user (limited count)
- UserEntryTransitionHistory — transition between entries (drives "related" section)
- UserEntryVisitHistory — visit log per user/entry
- SearchHistory, EntryVisitHistory, EntryTransitionHistory — global (non-user) aggregates
- EntryHitUserSearchHistory, EntryHitSearchHistory — search result hit tracking


## System / configuration

File: rsshistory/models/system.py

- ConfigurationEntry — single-row application configuration (crawling flags, export paths,
  GitHub tokens, feature toggles, remote crawling server URL, etc.)
- SystemOperation — operational state flags
- UserConfig — per-user configuration
- AppLogging / AppLoggingController — application log records


## Domains

File: rsshistory/models/domains.py

- Domains — domain-level metadata and ratings
- DomainsSuffixes, DomainsTlds, DomainsMains — TLD / suffix decomposition

Controller: DomainsController (rsshistory/controllers/domains.py)


## Other models

- ApiKeys (models/apikeys.py) — API key management
- Browser (models/browser.py) — configured browser/crawler profiles with priorities
- BlockEntryList, BlockEntry (models/blockentry.py) — URL block lists
- Credentials (models/credentials.py) — stored credentials (IMAP, GitHub, etc.)
- DataExport, SourceExportHistory (models/export.py) — export job definitions and history
- EntryRules (models/entryrules.py) — URL/content-based accept/reject rules
- Gateway (models/gateway.py) — proxy/gateway definitions
- KeyWords (models/keywords.py) — keyword extraction results
- ModelFiles (models/modelfiles.py) — downloaded file references
- ReadLater (models/readlater.py) — read-later queue
- ReadMarkers (models/readmarkers.py) — read position markers
- SearchView (models/searchview.py) — saved search view definitions with priorities
- SocialData (models/social.py) — social metrics (likes, shares) per entry
