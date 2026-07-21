from pathlib import Path

import pytest
from defusedxml.common import DefusedXmlException

from parsers import updates, xml2csv


MALICIOUS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE root [
  <!ENTITY payload "expanded">
]>
<root>&payload;</root>
"""


def test_xml2csv_rejects_entity_declarations(tmp_path: Path) -> None:
    xml_path = tmp_path / "malicious.xml"
    output_path = tmp_path / "report.csv"
    xml_path.write_text(MALICIOUS_XML, encoding="utf-8")

    with pytest.raises(DefusedXmlException):
        xml2csv(xml_path, output_path)

    assert not output_path.exists()


def test_updates_rejects_entity_declarations(tmp_path: Path) -> None:
    xml_path = tmp_path / "malicious.xml"
    output_path = tmp_path / "updates.xlsx"
    xml_path.write_text(MALICIOUS_XML, encoding="utf-8")

    with pytest.raises(DefusedXmlException):
        updates(xml_path, output_path=output_path)

    assert not output_path.exists()
