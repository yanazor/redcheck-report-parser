from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def escape(value: object) -> str:
    return str(value).replace("|", r"\|").replace("\n", " ").strip()


def pip_audit_lines(payload: Any) -> list[str]:
    dependencies = payload.get("dependencies", []) if isinstance(payload, dict) else payload
    dependencies = dependencies if isinstance(dependencies, list) else []
    findings: list[tuple[str, str, str, str]] = []

    for dependency in dependencies:
        if not isinstance(dependency, dict):
            continue
        for vulnerability in dependency.get("vulns", []):
            if not isinstance(vulnerability, dict):
                continue
            fixes = vulnerability.get("fix_versions", [])
            findings.append(
                (
                    escape(dependency.get("name", "unknown")),
                    escape(dependency.get("version", "unknown")),
                    escape(vulnerability.get("id", "unknown")),
                    ", ".join(map(escape, fixes)) if fixes else "Not reported",
                )
            )

    lines = ["## pip-audit", ""]
    if not findings:
        return lines + [
            f"✅ No known vulnerabilities found across {len(dependencies)} resolved dependencies.",
            "",
        ]

    lines += [
        f"❌ Found {len(findings)} known vulnerability record(s).",
        "",
        "| Package | Version | Vulnerability | Fix versions |",
        "|---|---:|---|---|",
    ]
    lines += [f"| {name} | {version} | {vuln} | {fixes} |" for name, version, vuln, fixes in findings[:50]]
    return lines + [""]


def bandit_lines(payload: Any) -> list[str]:
    findings: list[dict[str, Any]] = []

    if isinstance(payload, dict):
        for run in payload.get("runs", []):
            if isinstance(run, dict):
                findings.extend(
                    item for item in run.get("results", []) if isinstance(item, dict)
                )

    lines = ["## Bandit", ""]
    if not findings:
        return lines + ["✅ No active medium-or-higher Bandit findings.", ""]

    lines += [
        f"❌ Found {len(findings)} active Bandit finding(s).",
        "",
        "| Rule | Severity | Confidence | Location | Finding |",
        "|---|---|---|---|---|",
    ]

    for finding in findings[:50]:
        properties = finding.get("properties", {})
        locations = finding.get("locations", [])
        physical = locations[0].get("physicalLocation", {}) if locations else {}
        artifact = physical.get("artifactLocation", {})
        region = physical.get("region", {})
        location = artifact.get("uri", "unknown")
        if region.get("startLine"):
            location = f"{location}:{region['startLine']}"

        lines.append(
            "| {rule} | {severity} | {confidence} | {location} | {message} |".format(
                rule=escape(finding.get("ruleId", "unknown")),
                severity=escape(properties.get("issue_severity", finding.get("level", "unknown"))),
                confidence=escape(properties.get("issue_confidence", "unknown")),
                location=escape(location),
                message=escape(finding.get("message", {}).get("text", "No description")),
            )
        )

    return lines + [""]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pip_audit_report", type=Path)
    parser.add_argument("bandit_report", type=Path)
    args = parser.parse_args()

    lines = [
        "# Python security checks",
        "",
        "Raw reports are retained as workflow artifacts. "
        "Bandit findings from trusted branch runs are uploaded to GitHub Code Scanning.",
        "",
    ]

    try:
        lines += pip_audit_lines(load_json(args.pip_audit_report))
    except (OSError, json.JSONDecodeError) as exc:
        lines += ["## pip-audit", "", f"⚠️ Could not read report: {escape(exc)}", ""]

    try:
        lines += bandit_lines(load_json(args.bandit_report))
    except (OSError, json.JSONDecodeError) as exc:
        lines += ["## Bandit", "", f"⚠️ Could not read report: {escape(exc)}", ""]

    text = "\n".join(lines) + "\n"
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf-8") as handle:
            handle.write(text)
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
