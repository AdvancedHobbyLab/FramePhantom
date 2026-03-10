import os
import re

from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtGui import QImage

from pathlib import Path

class CaptureStore(QObject):

    reload = pyqtSignal()
    new_capture = pyqtSignal(QImage)

    def __init__(self, settings):
        QObject.__init__(self)
        self.settings = settings
        self.path = ""

        self.next_index = 1

    def AddImage(self, image):
        if self.path != "":
            output_path = self.__get_capture_path(self.next_index)
            self.next_index += 1
            image = image.convertToFormat(QImage.Format.Format_ARGB32)
            if not image.save(str(output_path), "JPEG", 90):
                print("Error Writing to: "+str(output_path))

        self.new_capture.emit(image)

    def Reload(self, force=False):
        path = self.settings.value("Output/path", "")

        if Path(path) == self.path and not force:
            return

        print("Reloading Capture Store")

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

        self.reload.emit()

    def GetNumImages(self):
        return self.next_index-1

    def GetImage(self, index):
        image = QImage()
        image.load(self.__get_capture_path(index))
        return image

    def __get_capture_path(self, index):
        return str(Path(self.path) / ("Capture_"+str(index)+".jpg"))
