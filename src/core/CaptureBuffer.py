from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtGui import QImage

class CaptureBuffer(QObject):

    add_capture = pyqtSignal(QImage, int)
    remove_capture = pyqtSignal(QImage, int)
    new_length = pyqtSignal(int)

    def __init__(self, store):
        QObject.__init__(self, store)

        self.__store = store
        self.__store.new_capture.connect(self.__add_capture)
        self.__store.reload.connect(self.__reload_store)

        self.__buffer = {}

        self.__max_length = 1

    def __len__(self):
        return len(self.__buffer)

    def __getitem__(self, index):
        return self.__buffer[index]

    def SetMaxLength(self, max_length):
        # Do nothing if unchanged
        if max_length == self.__max_length:
            return

        # Remove extra items
        if len(self.__buffer) > max_length:
            count = len(self.__buffer)-max_length
            start = min(self.__buffer, default=self.__store.GetNumImages())
            for index in range(start, start+count):
                self.remove_capture.emit(self.__buffer[index], index)
                self.__buffer.pop(index)
        else:
            count = min(max_length, self.__store.GetNumImages())-len(self.__buffer)
            start = min(self.__buffer, default=self.__store.GetNumImages())
            for index in range(start-1, start-count-1, -1):
                image = self.__store.GetImage(index)
                self.__buffer[index] = image
                self.add_capture.emit(image, index)

        self.__max_length = max_length
        self.new_length.emit(max_length)

    def __add_capture(self, image):
        index = self.__store.GetNumImages()
        self.__buffer[index] = image
        self.add_capture.emit(image, index)

    def __reload_store(self):
        for index in reversed(self.__buffer):
            self.remove_capture.emit(self.__buffer[index], index)

        self.__buffer.clear()

        length = min(self.__max_length, self.__store.GetNumImages())
        for i in range(length):
            index = self.__store.GetNumImages() - i
            image = self.__store.GetImage(self.__store.GetNumImages()-i)
            self.__buffer[index] = image
            self.add_capture.emit(image, index)




