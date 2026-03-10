
import cv2

from PyQt6.QtCore import QObject, QThread, QMutex, pyqtSignal
from PyQt6.QtGui import QImage

class ImageSource(QObject):
    frame_ready = pyqtSignal(object)
    state_change = pyqtSignal(bool)

    class _VideoThread(QThread):
        def __init__(self, source):
            super().__init__()
            self.source = source
            self.running = False
            self.cap = None

        def run(self):
            while self.running:
                ret, frame = self.cap.read()
                if ret:
                    image = self.source._FrameToImage(frame)
                    self.source._UpdateFrame(image)

        def start(self):
            if self.cap is not None:
                return

            cap = cv2.VideoCapture(self.source.device)

            if not cap.isOpened():
                raise RuntimeError("Could not open camera: "+str(self.source.device))

            self.running = True
            self.cap = cap
            super().start()

        def stop(self):
            self.running = False
            self.wait()

            if self.cap is not None:
                self.cap.release()
                self.cap = None

    def __init__(self, device = None):
        super().__init__()
        self.device = device
        self.frame = None
        self.frame_mutex = QMutex()

        self._video_thread = self._VideoThread(self)

    def SetDevice(self, device):
        if self.device == device:
            return

        self.device = device

        self.StopVideo()

    def CaptureImage(self):
        if self.device is None:
            return QImage()

        frame = None
        self.frame_mutex.lock()
        if self.frame is not None:
            frame = self.frame
        else:
            try:
                cap = cv2.VideoCapture(self.device)
                if not cap.isOpened():
                    raise RuntimeError("Could not open camera: "+str(self.device))

                ret, f = cap.read()
                cap.release()

                if ret:
                    frame = self._FrameToImage(f)

            except RuntimeError as err:
                print("Error: ", repr(err))
                frame = QImage()

        self.frame_mutex.unlock()

        return frame

    def StartVideo(self):
        try:
            if self.device is None:
                raise RuntimeError("No device set")

            self._video_thread.start()
            self.state_change.emit(True)
        except RuntimeError as err:
            print("Error: ", repr(err))


    def StopVideo(self):
        self._video_thread.stop()
        self.frame = None
        self.state_change.emit(False)

    def _FrameToImage(self, frame):
        h, w, ch = frame.shape
        bytes_per_line = ch * w

        return QImage(
            frame.data,
            w,
            h,
            bytes_per_line,
            QImage.Format.Format_BGR888
        ).copy()

    def _UpdateFrame(self, image):
        self.frame_mutex.lock()
        self.frame = image
        self.frame_ready.emit(self.frame)
        self.frame_mutex.unlock()
