# URLs

All routes are under the rsshistory app namespace, mounted at /rsshistory/ in linklibrary/urls.py.
Source file: rsshistory/urls.py.

Routes prefixed with "api/" return JSON. All others return HTML views.


## Entries

    GET  entries/                          list of entries
    GET  entries-user-bookmarked/          bookmarked entries for current user
    GET  entries-archived/                 archived entries
    GET  entry/<pk>/                       entry detail
    GET  entry-archived/<pk>/              archived entry detail
    GET  api/entries/                      entries JSON
    GET  api/entries-user-bookmarked/      bookmarked entries JSON
    GET  api/entries-archived/             archived entries JSON
    GET  api/entry/<pk>/                   single entry JSON
    POST api/entry-add                     add entry (JSON body)
    GET  entry-add-simple                  simple add form
    GET  entry-add-ext                     extended add form
    GET  entry-is                          check if entry exists
    GET  entry-language/<pk>/              change entry language
    POST api/entry-reset-data/<pk>/        re-fetch all data from network
    POST api/entry-update-data/<pk>/       update missing data from network
    POST api/entry-reset-local-data/<pk>/  recalculate local derived fields
    GET  entry-edit/<pk>/                  edit form
    POST api/entry-remove/<pk>/            delete entry
    GET  entry-dislikes/<pk>/              mark disliked
    GET  entry-dead/<pk>/                  mark dead
    GET  entry-active/<pk>/                mark active
    GET  entry-clear-status/<pk>/          clear status
    POST api/entry-bookmark/<pk>/          bookmark
    POST api/entry-unbookmark/<pk>/        remove bookmark
    GET  entry-download-music/<pk>/        queue music download
    GET  entry-download-video/<pk>/        queue video download
    GET  entry-download/<pk>/              download entry file
    GET  entry-archive-edit/<pk>/          edit archived entry
    GET  entry-archive-bookmark/<pk>/      move archive entry to bookmarked
    GET  entry-archive-notbookmark/<pk>/   remove bookmark from archive entry
    GET  entry-archive-hide/<pk>/          hide archive entry
    GET  entry-archive-remove/<pk>/        delete archive entry
    GET  entries-archive-remove-all        delete all archived entries
    GET  entries-remove-all                delete all entries
    GET  entries-remove-nonbookmarked      delete non-bookmarked entries
    GET  entry-save/<pk>/                  save to Wayback Machine
    GET  api/entry-menu/<pk>/              entry action menu JSON
    GET  api/entry-related/<pk>/           related entries JSON
    GET  entry-parameters/<pk>/            entry display parameters
    GET  entry-op-parameters/<pk>/         entry operational parameters
    GET  is-entry-download/<pk>/           check download status
    GET  entry-status/<pk>/                entry status JSON


## Sources

    GET  sources/                          source list
    GET  source/<pk>/                      source detail
    GET  api/source/<pk>/                  source JSON
    GET  api/sources-all/                  all sources JSON
    GET  api/sources-enabled/              enabled sources JSON
    GET  sources-opml/                     OPML export
    POST api/sources-initialize/           seed default sources
    GET  source-add                        add source form
    GET  source-edit/<pk>/                 edit source form
    POST source-remove/<pk>/               delete source
    GET  source-remove-all                 delete all sources
    POST source-process-now/<pk>/          trigger immediate fetch
    GET  source-process-view/<pk>/         process view
    GET  source-enable/<pk>/               enable source
    GET  source-disable/<pk>/              disable source
    GET  source-make-not-fetch/<pk>/       mark as do-not-fetch
    GET  source-prio-up/<pk>/              increase priority
    GET  source-prio-down/<pk>/            decrease priority
    GET  source-entries/<pk>/              entries for source


## Domains

    GET  domains/                          domain list
    GET  domain/<pk>/                      domain detail
    GET  api/domain/<pk>/                  domain JSON
    GET  api/domains/                      all domains JSON
    GET  domain-entries/<pk>/              entries for domain


## Background jobs

    GET  api/backgroundjobs/              job queue JSON


## System / configuration

    GET  api/configuration-advanced/      advanced configuration JSON
    GET  api/indicators                   system indicators JSON
    GET  api/table-status/                table row counts JSON
    GET  api/system-status/               system health JSON
    GET  api/system-monitoring/           resource monitoring JSON
    GET  api/settings/                    settings JSON
    GET  api/export-status/               export status JSON
    GET  api/logs/                        application log JSON
    GET  api/search-container             search UI container JSON
    GET  api/global-container             global UI container JSON
    GET  api/personal-container           personal UI container JSON
    GET  api/tools-container              tools UI container JSON
    GET  api/users-container              users UI container JSON
    GET  api/wizard-setup-news            wizard: news setup JSON
    GET  api/wizard-setup-gallery         wizard: gallery setup JSON
    GET  api/-wizard-setup-search-engine  wizard: search engine setup JSON


## User history / search

    GET  get-search-suggestions-entries/<searchstring>/
    GET  get-search-suggestions-sources/<searchstring>/
    GET  api/user-search-history          search history JSON
    GET  get-user-browse-history          browse history
    GET  history-remove-all/              clear history


## Read later

    GET  get-read-later-queue/            read-later queue
    POST api/read-later-add/<pk>/         add to read-later
    POST api/read-later-remove/<pk>/      remove from read-later
    POST api/read-later-clear/            clear read-later queue


## User actions (votes, tags, comments, bookmarks)

Grouped under useractions and comments viewspkg modules. Standard CRUD per resource type.


## Entry rules

    GET  api/entry-rules/                 entry rules JSON


## Block lists

    GET  block-lists                      block list list view
    GET  api/block-lists                  block lists JSON
    GET  block-entries                    block entries list
    GET  block-lists-initialize           seed default block lists
    GET  block-lists-update               update all block lists
    GET  block-lists-clear                clear all block lists
    GET  block-list-update/<pk>/          update single block list
    GET  block-list-remove/<pk>/          remove block list


## Browsers / crawlers

    GET  browsers/                        browser profile list
    GET  browser/<pk>/                    browser detail
    GET  browser-add                      add browser profile
    GET  browser-edit/<pk>/               edit browser profile
    GET  browser-prio-up/<pk>/            increase priority
    GET  browser-prio-down/<pk>/          decrease priority


## Search views

    GET  searchviews/                     saved search list
    GET  searchview/<pk>/                 saved search detail
    GET  searchview-add                   add saved search
    GET  searchview-edit/<pk>/            edit saved search
    GET  searchview-remove/<pk>/          delete saved search
    GET  searchviews-initialize           seed default search views
    GET  searchview-prio-up/<pk>/
    GET  searchview-prio-down/<pk>/
    GET  search-engines                   available search engines


## Tools / debug

    GET  page-show-props                  inspect page properties
    GET  page-scan-link                   scan a link
    GET  page-scan-contents               scan page contents
    GET  page-verify                      verify URL
    GET  page-add-many-links              bulk link add form
    GET  download-music-url               queue music download by URL
    GET  download-video-url               queue video download by URL
    GET  download-url                     generic download by URL
    GET  is-url-allowed                   check URL acceptance
    GET  cleanup-link                     normalise / clean a URL (HTML)
    GET  api/cleanup-link                 normalise URL (JSON)
    GET  api/link-input-suggestions       link autocomplete suggestions
    GET  api/source-input-suggestions     source autocomplete suggestions
    GET  api/page-properties              page metadata JSON
    GET  gateways                         gateway list
    GET  gateways-initialize              seed default gateways
    GET  gmail-auth / oauth2callback      Gmail OAuth flow


## Auth

    /accounts/ — Django built-in auth (login, logout, password change)
