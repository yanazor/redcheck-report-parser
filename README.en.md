# RedCheck Report Parser

An unofficial utility for converting RedCheck XML reports into Excel workbooks.

The project was developed and used with the RedCheck report format available in **September 2022**. RedCheck still supports XML result export, but compatibility with the current XML structure has not yet been verified.

**An update for the current report format is expected.**

## Features

- Convert one XML report into a summarized Excel workbook.
- Compare reports created before and after remediation work.
- Build per-host lists of Microsoft KB updates.
- Map IP addresses to host names using an optional CSV file.
- Add remediation data from the FSTEC BDU `vullist.xlsx` export.

## Compatibility

| Data source | Status |
|---|---|
| RedCheck XML, September 2022 | Supported |
| Current RedCheck XML | Verification and update expected |
| Current FSTEC BDU `vullist.xlsx` | Supported |

RedCheck currently supports CSV/XML result export:

```text
https://www.redcheck.ru/capabilities/
```

## XML examples

The `examples/` directory contains two synthetic XML fixtures:

```text
redcheck-2022-before.synthetic.xml
redcheck-2022-after.synthetic.xml
```

They reproduce the structure expected by the parser and are used to test conversion and before/after comparison. They are not genuine RedCheck exports.

## Installation

Python 3.10 or newer is required.

```bash
python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

For the GUI:

```bash
python -m pip install -r requirements-gui.txt
```

## CLI

```bash
python redcheck_cli.py modernization report.xml \
  --output report-modernization.xlsx

python redcheck_cli.py service before.xml after.xml \
  --output report-service-comparison.xlsx

python redcheck_cli.py updates report.xml \
  --output report-updates.xlsx
```

Optional parameters:

```text
--address-map address-map.csv
--vullist vullist.xlsx
```

## GUI

```bash
python RedCheckParser.py
```

## Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Documentation

- [`docs/OUTPUT.md`](docs/OUTPUT.md)
- [`docs/COMPATIBILITY.md`](docs/COMPATIBILITY.md)
- [`ROADMAP.md`](ROADMAP.md)

## License

[MIT License](LICENSE).

RedCheck is a product of ALTEKS-SOFT. This repository is not an official RedCheck component.
