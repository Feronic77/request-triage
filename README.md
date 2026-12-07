# Campus Request Triage

[Open the public browser demo](https://feronic77.github.io/request-triage/). The demo runs the original Python functions in a browser worker, with synthetic fixtures.

## Local browser interface

Open PowerShell in this repository and run:

```powershell
python .\workbench\server.py
```

When PowerShell prints **Campus Request Triage is ready**, open <http://127.0.0.1:8012>. The browser interface runs the same Python functions as the command-line tool. Python 3.11 or later is required.

## Command-line demo

```powershell
python .\triage.py "wifi network not working"
python .\triage.py --evaluate
```

The Wi-Fi request routes to IT. The tiny synthetic evaluation scores 4/5 and exposes an error on a mixed-topic ticket expected to go to manual review.
