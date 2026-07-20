from pathlib import Path

import pandas as pd

from fstec import load_vullist


def test_vullist_loader_detects_header(tmp_path):
    path = tmp_path / "vullist.xlsx"

    rows = [
        ["Описание уязвимостей", None, None],
        ["Общая информация", None, None],
        ["Идентификатор", "Название", "Возможные меры по устранению"],
        ["BDU:2022-00001", "Example", "Установить обновление"],
    ]

    pd.DataFrame(rows).to_excel(
        path,
        sheet_name="Уязвимости",
        index=False,
        header=False,
    )

    result = load_vullist(path)
    assert result.to_dict("records") == [
        {
            "ref_id": "BDU:2022-00001",
            "Возможные меры по устранению": "Установить обновление",
        }
    ]
