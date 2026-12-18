# Website Performance Toolkit
A Python command-line utility to inspect local HTML for technical SEO, accessibility and performance-related signals. No API keys, dependencies or network requests.

## Run
```sh
python3 audit.py sample.html
python3 audit.py sample.html --json
python3 -m unittest -v
```
Python 3.10+.

## Checks
HTML parser-based checks cover titles, descriptions, canonical tags, language, main landmark, H1 and heading hierarchy, alt attributes, duplicate IDs, explicitly associated form labels, viewport, image dimensions and script loading. Results carry evidence and remediation for review findings.

## Limitations
These are static heuristics; passing them does not establish WCAG conformance, search rankings, page speed or Core Web Vitals. Dynamic JavaScript, visual contrast, keyboard behaviour, implicit labels and actual performance require manual browser evaluation. The tool reads local files only.
