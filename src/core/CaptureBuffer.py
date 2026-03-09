from PyQt6.QtCore import QObject
from PyQt6.QtGui import QImage

from pathlib import Path

class CaptureBuffer(QObject):

    def __init__(self, settings):
        QObject.__init__(self)
        self.settings = settings
        self.path = ""

        self.next_index = 1

        self.buffer = []

        self.ReloadBuffer()

    def AddImage(self, image):
        if self.path != "":
            output_path = self.path / ("Capture_"+str(self.next_index)+".png")
            self.next_index += 1
            image = image.convertToFormat(QImage.Format.Format_ARGB32)
            if not image.save(str(output_path)):
                print("Error Writing to: "+str(output_path))

        self.buffer.append(image)

    def ReloadBuffer(self):
        print("Reloading buffer")
        path = self.settings.value("Output/path", "")

        if path != "":
            self.next_index = 1
            self.buffer = []

            # Read files from Disk

        self.path = Path(path)
        print(path)
