Most of the scripts in this directory are invoked by make. Others are
used to assist manual curation of the databases.

* regenerate-data.py

  Updates the file `generated-data.csv` (containing authors, pub
  counts, and areas) by processing DBLP and
  `faculty-affiliations.csv`. Invoked by the top-level Makefile (plain
  old `make`).

* make-web-pages.py
* clean-web-pages.py

  These scripts search for likely home pages and add them to
  `homepages.csv`, and then "clean" the updated `homepages.csv`
  database (sorting it into a new file).  The top-level `make
  home-pages` invokes both of these and replaces the old file with the
  new one.

* fix-dblp.sh

  Cleans up DBLP for later processing. This step needs to be done for
  each update of the local DBLP database, and is invoked by `make
  update-dblp`.

* dblp-lookup.sh

  This script is used to find the likely DBLP canonical name for many
  authors at a time. It takes an input file of names (one per line)
  and for each line, outputs the best matches found in the on-line
  DBLP database.

* generate-aliases.py

  Mines the DBLP file for author aliases. The generated file is
  currently manually sorted and combined with the existing
  `dblp-aliases.csv` file, which also contains manually-added aliases
  not present in DBLP.

## Institution-request helpers

Used when validating "Add ... to the list of institutions" issues (see
`docs/institutions.md` and `INSTITUTIONS.md`). All are plain
`python3 util/<script>` commands that fetch with `curl`, so they use the
system CA store.

* wikipedia-check.py

  `python3 util/wikipedia-check.py "University of Tours" ...`
  Reports whether each title has an English Wikipedia entry (an
  eligibility requirement), following redirects, and prints the
  resolved title and intro. Use the resolved title as the
  institution's name when possible.

* page-snippets.py

  `python3 util/page-snippets.py "phd,doctor" URL ...` prints the page
  title and short text snippets around each keyword.
  `python3 util/page-snippets.py "links:phd,博士" URL ...` lists the links
  whose text or href matches instead. Use it to find and quote CS PhD
  evidence (program pages, doctoral admissions lists, discipline
  authorizations) without dumping whole pages. Handles UTF-8 and GB18030.

* theses-fr-search.py

  `python3 util/theses-fr-search.py "informatique tours" tours informatique`
  Searches theses.fr for theses at a French institution in a
  discipline, and shows the doctoral school and thesis directors. This
  is evidence that the institution awards a CS doctorate and that its
  faculty direct theses alone.

* institution-add.py

  `python3 util/institution-add.py [--dry-run] "Name,region,cc,https://homepage/" ...`
  Validates each row (name of 37 characters or fewer, valid region,
  country code present in `countries.csv`, no duplicate), then inserts
  it into `institutions.csv` in its byte-wise sorted position. CRLF
  line endings are kept, so the diff contains only the new rows. If any
  row fails, nothing is written.

* post-issue-comments.py

  `python3 util/post-issue-comments.py DIR --sha SHA [--keep-open N,...] [--not-planned N,...] [--dry-run]`
  Posts each reviewed draft `DIR/<issue>.md` as a comment on that issue,
  replacing `{SHA}` with the commit hash, then closes the issue as
  completed. Issues listed in `--keep-open` (e.g. needs-clarification)
  are left open, and issues in `--not-planned` are closed as not
  planned. A pushed commit message containing `closes #N` already
  closes the issue, so the close step then just warns.
