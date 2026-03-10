from PyQt6.QtWidgets import (
    QMainWindow, QGraphicsView, QGraphicsScene, QWidget, QVBoxLayout,
    QPushButton
)
from PyQt6.QtGui import QPixmap, QCloseEvent, QAction
from PyQt6.QtCore import QSettings

from src.gui.ImageView import ImageView
from src.gui.SettingsDialog import SettingsDialog
from src.core.ImageSource import ImageSource
from src.core.CaptureStore import CaptureStore
from src.core.CaptureBuffer import CaptureBuffer
from src.core import Device


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Frame Phantom")

        self._settings = QSettings("AHL", "FramePhantom")

        self.image_source = ImageSource()
        self.capture_store = CaptureStore(self._settings)
        self.capture_buffer = CaptureBuffer(self.capture_store)

        # Create MenuBar
        menu_bar = self.menuBar()

        # File menu
        file_menu = menu_bar.addMenu("&File")

        # Settings Dialog
        settings_action = QAction("S&ettings...", self)
        settings_action.triggered.connect(self.__open_settings)
        file_menu.addAction(settings_action)

        # Exit action
        exit_action = QAction("E&xit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()

        # Create ImageView
        self.view = ImageView()
        self.view.setMinimumSize(720, 480)
        self.view.SetCaptureBuffer(self.capture_buffer)
        layout.addWidget(self.view)

        # Create Capture Button
        self.capture_button = QPushButton("Capture")
        self.capture_button.clicked.connect(self.__capture_button_clicked)
        layout.addWidget(self.capture_button)

        # Create Skin Button
        self.skin_button = QPushButton("Add Skin")
        self.skin_button.clicked.connect(self.__toggle_skin)
        layout.addWidget(self.skin_button)

        self.skin_enabled = False
        self.image_source.frame_ready.connect(self.__skin_update)
        self.image_source.state_change.connect(self.__video_state_change)

        central_widget.setLayout(layout)

        # Load Settings
        self.__load_settings()

        self.capture_store.Reload(force=True)

    def __capture_button_clicked(self, clicked):
        image = self.image_source.CaptureImage()

        self.capture_store.AddImage(image)

    def __toggle_skin(self, clicked):
        if not self.skin_enabled:
            self.view.ShowOverlay()
            self.image_source.StartVideo()
        else:
            self.view.HideOverlay()
            self.image_source.StopVideo()

    def __video_state_change(self, state):
        if state:
            self.skin_enabled = True
            self.skin_button.setText("Remove Skin")
        else:
            self.skin_enabled = False
            self.skin_button.setText("Add Skin")

    def __skin_update(self, image):
        self.view.SetOverlay(image)

    def __open_settings(self):
        dialog = SettingsDialog(self, self._settings)
        dialog.exec()

        self.__load_settings()

        self.capture_store.Reload()

    def __load_settings(self):
        self._settings.beginGroup("Source")
        device = self._settings.value("device", "")
        if device != "":
            self.image_source.SetDevice(device)
        self._settings.endGroup()

        self.capture_buffer.SetMaxLength(int(self._settings.value("Display/max_buffer", 1)))


    def closeEvent(self, event: QCloseEvent):
        self.image_source.StopVideo()
        super().closeEvent(event)