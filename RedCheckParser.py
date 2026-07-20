from __future__ import annotations

import sys
from pathlib import Path

from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QFileDialog, QMessageBox

import design
import parsers
from fstec import find_default_vullist


APP_DIR = Path(__file__).resolve().parent


class RedCheckParserWindow(QtWidgets.QMainWindow, design.Ui_MainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)

        self.radioButton.toggled.connect(self.radio1_clicked)
        self.radioButton_2.toggled.connect(self.radio2_clicked)
        self.radioButton_3.toggled.connect(self.radio3_clicked)

        self.pushButton_3.clicked.connect(self.select_file_updates)
        self.pushButton_4.clicked.connect(self.select_file_modernization)
        self.pushButton_6.clicked.connect(self.generate_report)
        self.pushButton_5.clicked.connect(self.select_file_mapping)
        self.pushButton.clicked.connect(self.select_file_before)
        self.pushButton_2.clicked.connect(self.select_file_after)

    def _select_file(self, title: str, file_filter: str) -> str:
        return QFileDialog.getOpenFileName(
            self,
            title,
            str(Path.home()),
            file_filter,
        )[0]

    def select_file_modernization(self) -> None:
        self.lineEdit.setText(self._select_file("Выберите XML", "XML Files (*.xml)"))

    def select_file_before(self) -> None:
        self.lineEdit_4.setText(self._select_file("Выберите XML до работ", "XML Files (*.xml)"))

    def select_file_after(self) -> None:
        self.lineEdit_5.setText(self._select_file("Выберите XML после работ", "XML Files (*.xml)"))

    def select_file_mapping(self) -> None:
        self.lineEdit_2.setText(self._select_file("Выберите CSV", "CSV Files (*.csv)"))

    def select_file_updates(self) -> None:
        self.lineEdit_3.setText(self._select_file("Выберите XML", "XML Files (*.xml)"))

    def _default_vullist(self) -> Path | None:
        return find_default_vullist([Path.cwd(), APP_DIR])

    def generate_report(self) -> None:
        self.lineEdit_6.setText("Выполняется…")
        QtWidgets.QApplication.processEvents()

        try:
            vullist_path = self._default_vullist()
            address_map = self.lineEdit_2.text() or None

            if self.radioButton.isChecked():
                if not self.lineEdit.text():
                    raise ValueError("Не выбран XML-отчёт.")
                output = parsers.modernization(
                    self.lineEdit.text(),
                    address_map=address_map,
                    vullist_path=vullist_path,
                    output_path=Path.cwd() / "report-modernization.xlsx",
                )

            elif self.radioButton_2.isChecked():
                if not self.lineEdit_4.text() or not self.lineEdit_5.text():
                    raise ValueError("Нужно выбрать отчёты до и после работ.")
                output = parsers.service_comparison(
                    self.lineEdit_4.text(),
                    self.lineEdit_5.text(),
                    address_map=address_map,
                    vullist_path=vullist_path,
                    output_path=Path.cwd() / "report-service-comparison.xlsx",
                )

            elif self.radioButton_3.isChecked():
                if not self.lineEdit_3.text():
                    raise ValueError("Не выбран XML-отчёт.")
                output = parsers.updates(
                    self.lineEdit_3.text(),
                    output_path=Path.cwd() / "report-updates.xlsx",
                )
            else:
                raise ValueError("Выберите тип отчёта.")

            self.lineEdit_6.setText(f"Готово: {output.name}")
        except Exception as exc:
            self.lineEdit_6.setText("Ошибка")
            QMessageBox.critical(self, "Ошибка", str(exc))

    def radio1_clicked(self, enabled: bool) -> None:
        if enabled:
            self.lineEdit_6.setText("")
            self.pushButton_4.setEnabled(True)
            self.pushButton_5.setEnabled(True)
            self.pushButton.setEnabled(False)
            self.pushButton_2.setEnabled(False)
            self.pushButton_6.setEnabled(True)
            self.pushButton_3.setEnabled(False)

    def radio2_clicked(self, enabled: bool) -> None:
        if enabled:
            self.lineEdit_6.setText("")
            self.pushButton.setEnabled(True)
            self.pushButton_2.setEnabled(True)
            self.pushButton_4.setEnabled(False)
            self.pushButton_5.setEnabled(True)
            self.pushButton_6.setEnabled(True)
            self.pushButton_3.setEnabled(False)

    def radio3_clicked(self, enabled: bool) -> None:
        if enabled:
            self.lineEdit_6.setText("")
            self.pushButton.setEnabled(False)
            self.pushButton_2.setEnabled(False)
            self.pushButton_4.setEnabled(False)
            self.pushButton_5.setEnabled(False)
            self.pushButton_3.setEnabled(True)
            self.pushButton_6.setEnabled(True)


def main() -> int:
    app = QtWidgets.QApplication(sys.argv)
    window = RedCheckParserWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
