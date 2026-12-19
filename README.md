# Nathan Clack

Source for [nclack.github.io](https://nclack.github.io/). Everything in this repository is public.

## Build

Install Quarto 1.11.9 and Python 3.9 or later. Run `quarto render` in this directory.
If Quarto is installed locally at `.tools/bin/quarto`, use that executable instead.
Preview the full build with `python3 -m http.server 8000 --bind 127.0.0.1 --directory _site`.
Open <http://127.0.0.1:8000/>. The render hook checks local page links, headings,
and RSS entries. The workflow renders pull requests and deploys main to GitHub Pages.

## Writing

Each published piece lives in `writing/{notes,articles,announcements}/<slug>/index.qmd`
with its public assets. Use title, description, date, kind, and categories in the
front matter. HTML is the primary output. Code execution is disabled by default.
Keep page paths stable. Update published pieces here.

The home page and archive share a listing template. Add independent publications
to `writing/external.yml` with their original HTTPS URL, unique title and date.
The post-render hook restores those URLs in the [feed](https://nclack.github.io/writing/index.xml).
