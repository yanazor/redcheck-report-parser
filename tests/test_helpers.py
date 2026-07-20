import pandas as pd

import sup_funcs


def test_severity_translation():
    source = pd.DataFrame({"def_severity": ["Critical", "High", "Medium", "Low", "Info"]})
    result = sup_funcs.severity_rus(source)
    assert result["def_severity"].tolist() == [
        "Критический",
        "Высокий",
        "Средний",
        "Низкий",
        "Info",
    ]


def test_ip_mapping_falls_back_to_address(tmp_path):
    mapping = tmp_path / "mapping.csv"
    mapping.write_text("address;name\n192.0.2.10;server-01\n", encoding="utf-8")

    frame = pd.DataFrame(
        [
            {
                "address": "192.0.2.10",
                "product": "Example",
                "title": "Issue",
                "def_description": "Description",
                "def_severity": "High",
                "def_remediation": "Fix",
                "reference_source": "CVE",
                "ref_id": "CVE-2022-0001",
                "ref_url": "https://example.invalid",
                "def_altx_id": "ALT-1",
            },
            {
                "address": "192.0.2.20",
                "product": "Example",
                "title": "Issue",
                "def_description": "Description",
                "def_severity": "High",
                "def_remediation": "Fix",
                "reference_source": "CVE",
                "ref_id": "CVE-2022-0001",
                "ref_url": "https://example.invalid",
                "def_altx_id": "ALT-1",
            },
        ]
    )

    result = sup_funcs.ip2names(frame, mapping)
    assert result["name"].tolist() == ["server-01", "192.0.2.20"]


def test_group_name():
    frame = pd.DataFrame(
        [
            {"def_altx_id": "A", "name": "host-2", "title": "x"},
            {"def_altx_id": "A", "name": "host-1", "title": "x"},
        ]
    )
    result = sup_funcs.group_name(frame)
    assert len(result) == 1
    assert result.iloc[0]["name"] == "['host-1', 'host-2']"
