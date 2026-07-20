from pathlib import Path

import pandas as pd

from parsers import modernization, service_comparison, updates


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_modernization_report(tmp_path):
    output = modernization(
        EXAMPLES / "redcheck-2022-before.synthetic.xml",
        address_map=EXAMPLES / "address-map.example.csv",
        output_path=tmp_path / "modernization.xlsx",
    )
    frame = pd.read_excel(output)
    assert len(frame) == 2
    assert "Уровень риска" in frame.columns


def test_service_comparison_report(tmp_path):
    output = service_comparison(
        EXAMPLES / "redcheck-2022-before.synthetic.xml",
        EXAMPLES / "redcheck-2022-after.synthetic.xml",
        address_map=EXAMPLES / "address-map.example.csv",
        output_path=tmp_path / "service.xlsx",
    )
    frame = pd.read_excel(output)
    statuses = set(frame["Устранена Да/нет"])
    assert "Да" in statuses
    assert "Нет" in statuses


def test_updates_report(tmp_path):
    output = updates(
        EXAMPLES / "redcheck-2022-before.synthetic.xml",
        output_path=tmp_path / "updates.xlsx",
    )
    frame = pd.read_excel(output)
    assert "192.0.2.10" in frame.columns
    assert "KB5000001" in set(frame["192.0.2.10"].dropna())
