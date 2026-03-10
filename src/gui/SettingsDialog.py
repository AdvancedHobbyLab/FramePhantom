from PyQt6.QtWidgets import (
    QApplication, QDialog, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QCheckBox, QPushButton, QTabWidget, QComboBox, QSpinBox,
    QFileDialog
)
from PyQt6.QtGui import QStandardItemModel, QStandardItem
from PyQt6.QtCore import Qt, QSettings

from src.core import Device

class SettingsDialog(QDialog):
    def __init__(self, parent, settings):
        super().__init__(parent)

        self.setWindowTitle("Settings")

        self._settings = settings

        # Build Widgets
        layout = QVBoxLayout()
        layout.addStretch()
        layout.addLayout(self.__build_source_settings())
        layout.addLayout(self.__build_button_box())
        self.setLayout(layout)

    def __build_source_settings(self):
        # Build Model of Devices
        devices = Device.GetDeviceList()

        model = QStandardItemModel()
        model.setHorizontalHeaderLabels(["Display", "Value"])
        for dev in devices:
            item = QStandardItem(dev[0])
            item.setData(dev[1], Qt.ItemDataRole.UserRole)
            model.appendRow(item)

        # Create Layout
        layout = QGridLayout()
        layout.setColumnStretch(0, 0)
        layout.setColumnStretch(1, 1)

        # Add Device Selection
        layout.addWidget(QLabel("Source: "), 0, 0)

        self.device = QComboBox()
        self.device.setModel(model)
        layout.addWidget(self.device, 0, 1)

        self._settings.beginGroup("Source")
        device = self._settings.value("device", "")
        self._settings.endGroup()

        for row in range(model.rowCount()):
            item = model.item(row)
            if item.data(Qt.ItemDataRole.UserRole) == device:
                self.device.setCurrentIndex(row)
                break

        # Add Save Directory
        self.output_edit = QLineEdit(self._settings.value("Output/path", ""))
        self.output_button = QPushButton("Select Folder")
        self.output_button.clicked.connect(self.__output_button_clicked)

        layout.addWidget(QLabel("Output: "), 1, 0)

        hbox = QHBoxLayout()
        hbox.addWidget(self.output_edit)
        hbox.addWidget(self.output_button)
        layout.addLayout(hbox, 1, 1)

        # Add Buffer Control
        self.max_buffer = QSpinBox()
        self.max_buffer.setMinimum(1)
        self.max_buffer.setMaximum(20)
        self.max_buffer.setValue(int(self._settings.value("Display/max_buffer", 1)))

        layout.addWidget(QLabel("Max Buffer: "), 2, 0)
        layout.addWidget(self.max_buffer, 2, 1)

        return layout

    def __build_button_box(self):
        # Buttons: Save / Cancel
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)

        # Connect buttons
        save_btn.clicked.connect(self.__save_clicked)
        save_btn.clicked.connect(self.accept)  # accept closes dialog with QDialog.Accepted
        cancel_btn.clicked.connect(self.reject)  # reject closes with QDialog.Rejected

        return buttons_layout

    def __save_clicked(self):
        settings = self._settings

        settings.beginGroup("Source")

        settings.setValue("device", self.device.currentData(Qt.ItemDataRole.UserRole))

        settings.endGroup()

        settings.setValue("Output/path", self.output_edit.text())

        settings.setValue("Display/max_buffer", self.max_buffer.value())

    def __output_button_clicked(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Folder",
            self.output_edit.text(),  # starting directory
            QFileDialog.Option.ShowDirsOnly
        )

        if folder:
            self.output_edit.setText(folder)

