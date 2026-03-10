from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtGui import QImage

class CaptureBuffer(QObject):

    add_capture = pyqtSignal(QImage)
    remove_capture = pyqtSignal(QImage)
    new_length = pyqtSignal(int)

    def __init__(self, store):
        QObject.__init__(self, store)

        self.__store = store
        self.__store.new_capture.connect(self.__add_capture)
        self.__store.reload.connect(self.__reload_store)

        self.__buffer = []

        self.__max_length = 1

    def SetMaxLength(self, max_length):
        # Do nothing if unchanged
        if max_length == self.__max_length:
            return

        # Remove extra items
        if len(self.__buffer) > max_length:
            count = len(self.__buffer)-max_length
            for item in self.__buffer[-1:-1-count]:
                self.remove_capture.emit(item)
                self.__buffer.pop()
        else:
            # TODO: Load missing items from store
            pass

        self.__max_length = max_length
        self.new_length.emit(max_length)

    def __add_capture(self, image):
        self.__buffer.append(image)
        self.add_capture.emit(image)

    def __reload_store(self):
        for item in reversed(self.__buffer):
            self.remove_capture.emit(item)

        self.__buffer.clear()

        # TODO: Load max items from the store




