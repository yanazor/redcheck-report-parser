# Contributing to RedCheck Report Parser

Thank you for your interest in improving RedCheck Report Parser.

Contributions are welcome, including bug fixes, tests, documentation
improvements, compatibility research, parser improvements, and support for
newer RedCheck report schemas.

## Before You Start

Check the existing issues before opening a new one.

Use the appropriate issue template when reporting a bug or suggesting a
feature. For security vulnerabilities, follow the instructions in
`SECURITY.md` instead of creating a public issue.

## Project Scope

The current implementation is primarily designed for legacy RedCheck 2022 XML
reports.

Changes must preserve documented legacy behaviour unless the pull request
explicitly introduces a compatibility change.

Support for a newer RedCheck schema should be implemented separately from
legacy parsing logic whenever practical. A compatibility change should clearly
state:

- which RedCheck version or XML schema was tested;
- which existing behaviour is preserved;
- which fields or report structures changed;
- whether the change is backward compatible.

Do not claim compatibility with a RedCheck version that has not been tested
against an appropriate report or synthetic fixture.

## Development Environment

Create and activate a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip

Install development dependencies:

    python -m pip install -r requirements-dev.txt

Run the available tests before making changes:

    python -m pytest

## Making Changes

1. Fork or clone the repository.
2. Create a separate branch:

       git switch -c fix/short-description

3. Keep each change focused on one problem.
4. Preserve legacy RedCheck 2022 behaviour unless the change intentionally
   modifies it.
5. Add or update tests for parser and report-generation changes.
6. Update documentation when changing supported inputs, output columns,
   command-line options, compatibility status, or generated filenames.
7. Avoid unrelated formatting or refactoring in the same pull request.

Python changes should:

- use clear names and readable control flow;
- handle missing or malformed XML fields safely;
- provide useful error messages;
- avoid silently discarding report data;
- preserve deterministic report output where possible;
- keep parsing logic separate from Excel formatting where practical.

## Test Data and Sensitive Information

Never commit or include in issues, logs, screenshots, or pull requests:

- real RedCheck XML reports;
- real vulnerability scan results;
- real hostnames or IP addresses;
- infrastructure names;
- account names;
- customer or organization information;
- generated reports containing real data;
- passwords, tokens, private keys, or other secrets;
- locally downloaded vulnerability reference files such as `vullist.xlsx`.

Use only anonymized or synthetic fixtures.

For documentation and tests, use reserved example values such as:

    192.0.2.10
    192.0.2.20
    server-01.example
    server-02.example

A parser change should include a minimal synthetic XML fixture when existing
fixtures do not cover the affected structure.

Synthetic fixtures should:

- contain no copied production data;
- include only the fields necessary for the test;
- use fictional hosts, identifiers, and descriptions;
- be small enough to review manually;
- document the RedCheck schema or behaviour they represent.

## Testing

Run the full test suite:

    python -m pytest

Run the CLI against a synthetic report:

    python redcheck_cli.py modernization \
        examples/redcheck-2022-before.synthetic.xml \
        --address-map examples/address-map.example.csv \
        --output /tmp/redcheck-modernization-test.xlsx

Verify that:

- the command completes successfully;
- the expected Excel file is created;
- worksheets and columns remain correct;
- existing synthetic fixtures still produce expected results;
- malformed input produces a useful error;
- no real report data is present in generated test artifacts;
- generated `.xlsx` files are not added to Git.

Remove local test artifacts after checking them:

    rm -f /tmp/redcheck-modernization-test.xlsx

## Excel Output Changes

Changes to generated Excel reports should describe:

- which workbook or worksheet is affected;
- which columns were added, removed, or renamed;
- whether row ordering changed;
- whether deduplication or comparison logic changed;
- whether the change affects existing users or automation.

Where practical, add assertions that verify important worksheet names, headers,
and cell values.

Do not commit generated Excel files solely to demonstrate a change. Prefer
tests, documentation, or screenshots containing synthetic data.

## Dependency Changes

Explain why a new dependency is required.

Avoid adding dependencies when the same result can be implemented clearly with
the standard library or an existing dependency.

When updating a dependency, run the complete test suite and verify report
generation.

## Pull Requests

A pull request should:

- explain what was changed and why;
- describe how the change was tested;
- identify the affected RedCheck schema or version;
- include a regression test for bug fixes where possible;
- include a synthetic fixture for new XML structures where necessary;
- document changes to generated reports;
- remain limited to one logical change;
- pass the repository's automated checks;
- contain no real scan reports or infrastructure data.

Small and focused pull requests are easier to review than large unrelated
changes.

## Commit Messages

Use concise, descriptive commit messages, for example:

    Fix missing vulnerability field handling
    Add regression test for legacy XML parsing
    Document RedCheck schema compatibility
    Preserve worksheet order during report generation

## License

By submitting a contribution, you agree that it may be distributed under the
license used by this repository.
