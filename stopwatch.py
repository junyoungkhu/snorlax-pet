from PyQt5.QtCore import QObject, QTimer, pyqtSignal


class Stopwatch(QObject):
    tick = pyqtSignal(int)          # elapsed seconds
    hour_reached = pyqtSignal(int)  # how many hours completed

    def __init__(self, parent=None):
        super().__init__(parent)
        self.elapsed = 0
        self.running = False
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)

    def start(self):
        if not self.running:
            self.running = True
            self._timer.start()

    def pause(self):
        if self.running:
            self.running = False
            self._timer.stop()

    def reset(self):
        self.running = False
        self._timer.stop()
        self.elapsed = 0
        self.tick.emit(0)

    def _on_tick(self):
        self.elapsed += 1
        self.tick.emit(self.elapsed)
        if self.elapsed % 3600 == 0:
            self.hour_reached.emit(self.elapsed // 3600)
