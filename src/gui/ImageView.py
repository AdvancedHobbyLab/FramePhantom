from PyQt6.QtWidgets import (
    QGraphicsView, QGraphicsScene
)
from PyQt6.QtGui import QPixmap, QColor
from PyQt6.QtCore import Qt, QRectF

class ImageView(QGraphicsView):
    def __init__(self):
        super().__init__()

        self.setBackgroundBrush(QColor("black"))

        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        self.ghost_image = self.scene.createItemGroup([])
        self.ghost_image.setOpacity(.5) # Partially transparent
        self.ghost_image.setZValue(10)  # Render on top
        self.overlay_item = None

        self.__buffer = None

        self.__image_map = {}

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

    def SetOverlay(self, qimage, opacity=1.0):
        pixmap = QPixmap.fromImage(qimage)

        if self.overlay_item is None:
            self.overlay_item = self.scene.addPixmap(pixmap)
            self.overlay_item.setZValue(1)  # on bottom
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
        screen_rect = self.ghost_image.boundingRect()

        if self.overlay_item is not None:
            screen_rect = self.overlay_item.boundingRect()

        if screen_rect is not None:
            self.fitInView(screen_rect, Qt.AspectRatioMode.KeepAspectRatio)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.UpdateScreenRect()

    def __add_capture(self, image, index):
        pixmap = QPixmap.fromImage(image)
        item = self.scene.addPixmap(pixmap)
        self.ghost_image.addToGroup(item)
        item.setZValue(index)
        self.__image_map[index] = item
        item.setOpacity(0.2)

        self.UpdateScreenRect()

    def __remove_capture(self, image, index):
        image = self.__image_map[index]
        self.ghost_image.removeFromGroup(image)
        self.scene.removeItem(image)

        self.UpdateScreenRect()