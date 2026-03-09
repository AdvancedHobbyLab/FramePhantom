import os
import re

from PyQt5.QtCore import pyqtSignal
from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtGui import QImage

from pathlib import Path

class CaptureBuffer(QObject):

    reload_buffer = pyqtSignal()
    new_capture = pyqtSignal(QImage)

    def __init__(self, settings):
        QObject.__init__(self)
        self.settings = settings
        self.path = ""

        self.next_index = 1

    def AddImage(self, image):
        if self.path != "":
            output_path = self.path / ("Capture_"+str(self.next_index)+".jpg")
            self.next_index += 1
            image = image.convertToFormat(QImage.Format.Format_ARGB32)
            if not image.save(str(output_path), "JPEG", 90):
                print("Error Writing to: "+str(output_path))

        self.new_capture.emit(image)

    def ReloadBuffer(self, force=False):
        print("Reloading Buffer")
        path = self.settings.value("Output/path", "")

        if path == self.path and not force:
            return

        self.next_index = 1

        if path != "":
            files = []

            try:
                # Read files and capture order
                pattern = re.compile("^Capture_(\d+)\.jpg$")
                for f in os.listdir(path):
                    match = pattern.match(f)
                    if match:
                        files.append([f, match[1]])

            except Exception as e:
                print("Error loading files from disk: "+str(e))

            files.sort(key=lambda x: int(x[1]), reverse=True)

            if len(files)>0:
                self.next_index = int(files[0][1]) + 1

        self.path = Path(path)

        self.reload_buffer.emit()

        if len(files)>0:
            image = QImage()
            image.load(str(self.path/files[0][0]))
            self.new_capture.emit(image)
        else:
            self.new_capture.emit(QImage())
