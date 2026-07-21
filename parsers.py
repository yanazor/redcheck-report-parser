from __future__ import annotations

import csv
import re
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

from defusedxml.ElementTree import parse as safe_xml_parse
import pandas as pd

import sup_funcs
from fstec import VullistFormatError, load_vullist


class RedCheckFormatError(ValueError):
    """Raised when an XML file does not match the expected legacy structure."""


def _strip_namespaces(root: ET.Element) -> None:
    for element in root.iter():
        if "}" in element.tag:
            element.tag = element.tag.split("}", 1)[1]


def _require(parent: ET.Element | None, path: str, context: str) -> ET.Element:
    if parent is None:
        raise RedCheckFormatError(f"Отсутствует обязательный элемент: {context}")
    found = parent.find(path)
    if found is None:
        raise RedCheckFormatError(f"Отсутствует обязательный элемент: {context}/{path}")
    return found


def _text(parent: ET.Element | None, path: str, default: str = "") -> str:
    if parent is None:
        return default
    element = parent.find(path)
    return element.text if element is not None and element.text is not None else default


def _select_reference(definition: ET.Element) -> tuple[str, str, str]:
    references = definition.findall("reference")
    if not references:
        return "", "", ""

    def unpack(reference: ET.Element) -> tuple[str, str, str]:
        return (
            reference.attrib.get("source", ""),
            reference.attrib.get("ref_id", ""),
            reference.attrib.get("ref_url", ""),
        )

    for preferred_source in ("FSTEC", "CVE"):
        for reference in references:
            if reference.attrib.get("source") == preferred_source:
                return unpack(reference)

    return unpack(references[0])


def xml2csv(file: str | Path, filename: str | Path) -> Path:
    """Convert a RedCheck 2022-style XML report into an intermediate CSV."""

    xml_path = Path(file).expanduser().resolve()
    output_path = Path(filename).expanduser().resolve()

    tree = safe_xml_parse(xml_path)
    root = tree.getroot()
    _strip_namespaces(root)

    catalogs = _require(root, "catalogs", "root")
    targets_element = _require(catalogs, "targets", "catalogs")
    definitions_element = _require(catalogs, "definitions", "catalogs")
    body = _require(root, "body", "root")

    targets: dict[str, dict[str, str]] = {}
    for target in targets_element:
        target_id = target.attrib.get("inner_id")
        if not target_id:
            continue
        targets[target_id] = {
            "address": _text(target, "address"),
            "trt_description": _text(target, "description", "-"),
            "cpe": _text(target, "cpe"),
        }

    definitions: dict[str, dict[str, str]] = {}
    for definition in definitions_element.findall("definition"):
        inner_id = definition.attrib.get("inner_id")
        if not inner_id:
            continue
        source, ref_id, ref_url = _select_reference(definition)
        definitions[inner_id] = {
            "title": _text(definition, "title"),
            "def_description": _text(definition, "description"),
            "def_altx_id": definition.attrib.get("altx_id", inner_id),
            "def_severity": definition.attrib.get("severity", ""),
            "def_remediation": definition.attrib.get("remediation", ""),
            "reference_source": source,
            "ref_id": ref_id,
            "ref_url": ref_url,
        }

    columns = [
        "trt",
        "address",
        "trt_description",
        "cpe",
        "id",
        "start",
        "stop",
        "cred",
        "def",
        "item",
        "product",
        "title",
        "def_description",
        "def_altx_id",
        "def_severity",
        "def_remediation",
        "reference_source",
        "ref_id",
        "ref_url",
    ]

    rows: list[dict[str, str]] = []

    for job_report in body.findall("job_report"):
        for target_report in job_report.findall("target_report"):
            target_id = _text(target_report, "target")
            result = _require(target_report, "result", "target_report")
            target_data = targets.get(
                target_id,
                {"address": target_id, "trt_description": "-", "cpe": ""},
            )

            vulnerabilities = result.findall("vulnerability")
            for vulnerability in vulnerabilities:
                definition_id = vulnerability.attrib.get("inner_id", "")
                definition_data = definitions.get(
                    definition_id,
                    {
                        "title": "",
                        "def_description": "",
                        "def_altx_id": definition_id,
                        "def_severity": "",
                        "def_remediation": "",
                        "reference_source": "",
                        "ref_id": "",
                        "ref_url": "",
                    },
                )

                rows.append(
                    {
                        "trt": target_id,
                        "address": target_data["address"],
                        "trt_description": target_data["trt_description"],
                        "cpe": target_data["cpe"],
                        "id": result.attrib.get("id", ""),
                        "start": result.attrib.get("start", ""),
                        "stop": result.attrib.get("stop", ""),
                        "cred": result.attrib.get("cred", ""),
                        "def": definition_id,
                        "item": _text(vulnerability.find("detalization"), "item"),
                        "product": _text(vulnerability.find("products"), "product"),
                        **definition_data,
                    }
                )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            delimiter=";",
            lineterminator="\n",
            fieldnames=columns,
        )
        writer.writeheader()
        writer.writerows(rows)

    return output_path


def _read_xml_frame(xml_path: str | Path) -> pd.DataFrame:
    with tempfile.TemporaryDirectory(prefix="redcheck-parser-") as temp_dir:
        csv_path = Path(temp_dir) / "report.csv"
        xml2csv(xml_path, csv_path)
        return pd.read_csv(csv_path, sep=";", encoding="utf-8", dtype=object).fillna("")


def _enrich_with_vullist(
    frame: pd.DataFrame,
    vullist_path: str | Path | None,
) -> pd.DataFrame:
    result = frame.copy()
    if not vullist_path:
        result["Возможные меры по устранению"] = ""
        return result

    reference = load_vullist(vullist_path)
    return result.merge(reference, on="ref_id", how="left")


def _prepare_frame(
    frame: pd.DataFrame,
    address_map: str | Path | None,
) -> pd.DataFrame:
    keep_columns = [
        "address",
        "product",
        "title",
        "def_description",
        "def_severity",
        "def_remediation",
        "reference_source",
        "ref_id",
        "ref_url",
        "def_altx_id",
    ]

    result = frame[keep_columns].copy()
    result = sup_funcs.upd_regs(result)
    result = sup_funcs.ip2names(result, address_map)
    result = sup_funcs.severity_rus(result)
    result = sup_funcs.col_fstec(result)
    result = sup_funcs.group_name(result)
    return result


def modernization(
    xml_path: str | Path,
    *,
    address_map: str | Path | None = None,
    vullist_path: str | Path | None = None,
    output_path: str | Path = "report-modernization.xlsx",
) -> Path:
    frame = _prepare_frame(_read_xml_frame(xml_path), address_map)
    frame = _enrich_with_vullist(frame, vullist_path)

    frame = frame.sort_values(["product", "title"], na_position="last")
    frame = frame[
        [
            "name",
            "product",
            "title",
            "ref_url",
            "def_severity",
            "BDU FSTEC",
            "Возможные меры по устранению",
            "def_remediation",
        ]
    ]

    frame.columns = [
        "Место установки (ИМЯ)",
        "Группа программного обеспечения (Тип ПО)",
        "Тип уязвимости (описание)",
        "№ в БД общеизвестных уязвимостей",
        "Уровень риска",
        "БДУ ФСТЭК (+/-)",
        "Возможные меры по устранению уязвимости",
        "Рекомендация по устранению уязвимости",
    ]

    output = Path(output_path).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_excel(output, index=False)
    return output


def service_comparison(
    before_xml: str | Path,
    after_xml: str | Path,
    *,
    address_map: str | Path | None = None,
    vullist_path: str | Path | None = None,
    output_path: str | Path = "report-service-comparison.xlsx",
) -> Path:
    before = _prepare_frame(_read_xml_frame(before_xml), address_map)
    after = _prepare_frame(_read_xml_frame(after_xml), address_map)

    before_ids = set(before["def_altx_id"])
    after_ids = set(after["def_altx_id"])

    combined = pd.concat(
        [
            before.assign(_source="before"),
            after.assign(_source="after"),
        ],
        ignore_index=True,
    )

    combined = combined.sort_values("_source").drop_duplicates(
        subset=["def_altx_id"],
        keep="first",
    )

    combined["eliminated"] = combined["def_altx_id"].map(
        lambda item: "Да" if item in before_ids and item not in after_ids else "Нет"
    )
    combined["real_def"] = "-"
    eliminated_mask = combined["eliminated"] == "Да"
    combined.loc[eliminated_mask, "real_def"] = "Устранена во время проведения СО"
    combined.loc[
        eliminated_mask,
        "def_remediation",
    ] = "Устранена во время проведения СО"

    combined = _enrich_with_vullist(combined, vullist_path)
    combined.loc[
        combined["BDU FSTEC"] == "-",
        "Возможные меры по устранению",
    ] = "-"

    combined = combined[
        [
            "name",
            "product",
            "title",
            "def_description",
            "ref_url",
            "def_severity",
            "BDU FSTEC",
            "Возможные меры по устранению",
            "real_def",
            "eliminated",
            "def_remediation",
        ]
    ]

    combined.columns = [
        "Место установки (ИМЯ)",
        "Группа программного обеспечения (Тип ПО)",
        "Тип уязвимости (описание)",
        "Описание уязвимости",
        "№ в БД общеизвестных уязвимостей",
        "Уровень риска",
        "БДУ ФСТЭК (+/-)",
        "Возможные меры по устранению уязвимости",
        "Реализованная мера защиты",
        "Устранена Да/нет",
        "Рекомендация по устранению",
    ]

    output = Path(output_path).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    combined.to_excel(output, index=False)
    return output


def updates(
    xml_path: str | Path,
    *,
    output_path: str | Path = "report-updates.xlsx",
) -> Path:
    tree = safe_xml_parse(Path(xml_path).expanduser().resolve())
    root = tree.getroot()
    _strip_namespaces(root)

    catalogs = _require(root, "catalogs", "root")
    targets_element = _require(catalogs, "targets", "catalogs")
    definitions_element = _require(catalogs, "definitions", "catalogs")
    body = _require(root, "body", "root")

    targets = {
        target.attrib["inner_id"]: _text(target, "address")
        for target in targets_element
        if target.attrib.get("inner_id")
    }

    definitions: defaultdict[str, list[str]] = defaultdict(list)
    for definition in definitions_element.findall("definition"):
        inner_id = definition.attrib.get("inner_id", "")
        for reference in definition.findall("reference"):
            ref_id = reference.attrib.get("ref_id", "")
            if re.fullmatch(r"KB[0-9]{3,9}", ref_id):
                definitions[inner_id].append(ref_id)

    per_target: defaultdict[str, set[str]] = defaultdict(set)
    for job_report in body.findall("job_report"):
        for target_report in job_report.findall("target_report"):
            target_id = _text(target_report, "target")
            result = _require(target_report, "result", "target_report")
            for patch in result.findall("patch"):
                per_target[target_id].update(
                    definitions.get(patch.attrib.get("inner_id", ""), [])
                )

    columns = {
        targets.get(target_id, target_id): sorted(kb_values)
        for target_id, kb_values in per_target.items()
    }

    frame = pd.DataFrame(
        {
            address: pd.Series(kb_values, dtype="string")
            for address, kb_values in columns.items()
        }
    )

    output = Path(output_path).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_excel(output, index=False)
    return output


# Compatibility aliases for the original project API.
modern = modernization
services = service_comparison
