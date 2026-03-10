import sys
import signal
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

from src.gui.MainWindow import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setOrganizationDomain("com")
    app.setOrganizationName("ahl")
    app.setApplicationName("FramePhantom")
    app.setDesktopFileName("framephantom")
    app.setDesktopSettingsAware(True)

    app.aboutToQuit.connect(lambda: print("Exiting..."))

    def on_sigint(signum, frame):
        print()
        print("SIGINT received")
        app.quit()

    # Handle Keyboard Interrupts
    signal.signal(signal.SIGINT, on_sigint)

    timer = QTimer()
    timer.start(100)
    timer.timeout.connect(lambda: None)

    # Create and show the main window
    print("Starting...")
    window = MainWindow()
    window.show()

    sys.exit(app.exec())