from PyQt5.QtCore import QBuffer
from PyQt6.QtWidgets import (
    QGraphicsView, QGraphicsScene
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, QRectF

class ImageView(QGraphicsView):
    def __init__(self):
        super().__init__()

        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        self.base_item = None
        self.overlay_item = None

        self.__buffer = None

    def SetImage(self, qimage):
        if qimage is not None:
            pixmap = QPixmap.fromImage(qimage)

            if self.base_item is None:
                self.base_item = self.scene.addPixmap(pixmap)
            else:
                self.base_item.setPixmap(pixmap)
        else:
            if self.base_item is not None:
                self.scene.removeItem(self.base_item)
                self.base_item = None

        self.setSceneRect(QRectF(pixmap.rect()))
        self.UpdateScreenRect()

    def SetCaptureBuffer(self, buffer):
        if self.__buffer is not None:
            try:
                self.__buffer.add_capture.disconnect(self.__add_capture)
                self.__buffer.remove_capture.disconnect(self.__remove_capture)
            except TypeError:
                pass

        self.__buffer = buffer

        self.__buffer.add_capture.connect(self.__add_capture)
        self.__buffer.remove_capture.connect(self.__remove_capture)

    def SetOverlay(self, qimage, opacity=0.5):
        pixmap = QPixmap.fromImage(qimage)

        if self.overlay_item is None:
            self.overlay_item = self.scene.addPixmap(pixmap)
            self.overlay_item.setZValue(1)  # on top
        else:
            self.overlay_item.setPixmap(pixmap)

        self.overlay_item.setOpacity(opacity)
        self.UpdateScreenRect()

    def HideOverlay(self):
        if self.overlay_item is not None:
            self.overlay_item.setVisible(False)

    def ShowOverlay(self):
        if self.overlay_item is not None:
            self.overlay_item.setVisible(True)

    def SetOverlayOpacity(self, opacity):
        if self.overlay_item is not None:
            self.overlay_item.setOpacity(opacity)

    def UpdateScreenRect(self):
        screen_rect = None
        if self.base_item is not None:
            screen_rect = self.base_item.boundingRect()
        elif self.overlay_item is not None:
            screen_rect = self.overlay_item.boundingRect()

        if screen_rect is not None:
            self.fitInView(screen_rect, Qt.AspectRatioMode.KeepAspectRatio)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.UpdateScreenRect()

    def __add_capture(self, image):
        self.SetImage(image)

    def __remove_capture(self, image):
        pass