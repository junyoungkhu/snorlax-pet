import os
import random
import time
from PyQt5.QtWidgets import QWidget, QLabel, QMenu, QAction, QApplication, QPushButton
from PyQt5.QtCore import Qt, QTimer, QPoint, QSize
from PyQt5.QtGui import QPixmap, QTransform, QCursor

from stopwatch import Stopwatch
from notification import show_hour_notification

RESOURCE_DIR = os.path.join(os.path.dirname(__file__), "resources")


def _resource(name: str) -> str:
    return os.path.join(RESOURCE_DIR, name)


class PetWindow(QWidget):
    PET_WIDTH = 133
    PET_HEIGHT = 133
    MOVE_INTERVAL = 16
    SPEED_NORMAL = 3.0
    SPEED_BOOST  = 10.0
    BOOST_SEC    = 2.5   # 입력 후 부스트 유지 시간

    def __init__(self):
        super().__init__()
        self._setup_window()
        self._setup_character()
        self._setup_play_button()
        self._setup_timer_label()
        self._setup_stopwatch()
        self._setup_movement()
        self._setup_input_listener()
        self._drag_offset = QPoint()
        self._dragging = False

    # ------------------------------------------------------------------ setup

    def _setup_window(self):
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(self.PET_WIDTH, self.PET_HEIGHT + 24)

    def _setup_character(self):
        self._char_label = QLabel(self)
        self._char_label.setGeometry(0, 0, self.PET_WIDTH, self.PET_HEIGHT)
        self._char_label.setAlignment(Qt.AlignCenter)

        self._images = []
        for i in range(1, 5):
            path = _resource(f"snorlax_{i}.png")
            if os.path.exists(path):
                self._images.append(QPixmap(path))

        self._current_img_idx = 0
        self._facing_right = True
        if self._images:
            self._char_label.setPixmap(self._images[0])
        else:
            self._char_label.setText("잠만보")

    def _setup_play_button(self):
        btn_size = 48
        self._btn_play = QPushButton("⏸", self)
        self._btn_play.setGeometry(
            self.PET_WIDTH // 2 - btn_size // 2,
            self.PET_HEIGHT // 2 - btn_size // 2,
            btn_size, btn_size
        )
        self._btn_play.setFocusPolicy(Qt.NoFocus)
        self._btn_play.setStyleSheet(
            "QPushButton {"
            "  background: transparent; color: transparent;"
            "  border: none; outline: none; font-size: 22px;"
            "}"
            "QPushButton:hover {"
            "  color: rgba(255,255,255,230);"
            "  background: rgba(255,255,255,60);"
            "  border-radius: 24px;"
            "}"
            "QPushButton:pressed {"
            "  background: rgba(255,255,255,120);"
            "  border-radius: 24px;"
            "}"
        )
        self._btn_play.clicked.connect(self._toggle_movement)

    def _setup_timer_label(self):
        self._time_label = QLabel("00:00:00", self)
        self._time_label.setGeometry(0, self.PET_HEIGHT, self.PET_WIDTH, 24)
        self._time_label.setAlignment(Qt.AlignCenter)
        self._time_label.setStyleSheet(
            "color: white; background: rgba(0,0,0,130);"
            "border-radius: 6px; font-size: 12px;"
        )
        self._show_timer = True

    def _setup_stopwatch(self):
        self._sw = Stopwatch(self)
        self._sw.tick.connect(self._on_tick)
        self._sw.hour_reached.connect(show_hour_notification)

    def _setup_movement(self):
        screen = QApplication.primaryScreen().geometry()
        self._screen_w = screen.width()
        self._screen_h = screen.height()
        self._pos_x = float(random.randint(0, max(0, self._screen_w - self.PET_WIDTH)))
        self._pos_y = float(random.randint(0, max(0, self._screen_h - self.PET_HEIGHT - 24)))
        self.move(int(self._pos_x), int(self._pos_y))

        self._speed = self.SPEED_NORMAL
        self._boost_until = 0.0
        self._dx = self.SPEED_NORMAL
        self._dy = self.SPEED_NORMAL

        self._move_timer = QTimer(self)
        self._move_timer.setInterval(self.MOVE_INTERVAL)
        self._move_timer.timeout.connect(self._move_step)
        self._move_timer.start()

    def _setup_input_listener(self):
        """마우스 이동 폴링 + 전역 키보드 리스너로 입력 감지"""
        self._last_cursor = QCursor.pos()

        # 마우스 폴링 (100ms 간격)
        self._input_timer = QTimer(self)
        self._input_timer.setInterval(100)
        self._input_timer.timeout.connect(self._poll_mouse)
        self._input_timer.start()

        # 전역 키보드 리스너 (pynput, 백그라운드 스레드)
        try:
            from pynput import keyboard as kb
            def on_press(key):
                self._trigger_boost()
            self._kb_listener = kb.Listener(on_press=on_press, daemon=True)
            self._kb_listener.start()
        except Exception:
            pass

    def _poll_mouse(self):
        self._last_cursor = QCursor.pos()  # 위치만 갱신, 부스트 없음

    def _trigger_boost(self):
        self._boost_until = time.time() + self.BOOST_SEC

    # ----------------------------------------------------------------- movement

    def _move_step(self):
        if self._dragging:
            return

        # 속도 부드럽게 전환
        now = time.time()
        target = self.SPEED_BOOST if now < self._boost_until else self.SPEED_NORMAL
        if self._speed < target:
            self._speed = min(self._speed + 0.5, target)
        elif self._speed > target:
            self._speed = max(self._speed - 0.2, target)

        # 현재 방향 유지하며 속도 적용
        sign_x = 1.0 if self._dx >= 0 else -1.0
        sign_y = 1.0 if self._dy >= 0 else -1.0
        self._dx = sign_x * self._speed
        self._dy = sign_y * self._speed

        self._pos_x += self._dx
        self._pos_y += self._dy

        max_x = self._screen_w - self.PET_WIDTH
        max_y = self._screen_h - self.PET_HEIGHT - 24
        hit_wall = False

        if self._pos_x <= 0:
            self._pos_x = 0
            self._dx = abs(self._dx)
            self._set_facing(True)
            hit_wall = True
        elif self._pos_x >= max_x:
            self._pos_x = max_x
            self._dx = -abs(self._dx)
            self._set_facing(False)
            hit_wall = True

        if self._pos_y <= 0:
            self._pos_y = 0
            self._dy = abs(self._dy)
            hit_wall = True
        elif self._pos_y >= max_y:
            self._pos_y = max_y
            self._dy = -abs(self._dy)
            hit_wall = True

        if hit_wall:
            self._rotate_image()

        self.move(int(self._pos_x), int(self._pos_y))

    def _set_facing(self, right: bool):
        if self._facing_right == right:
            return
        self._facing_right = right
        if self._images:
            px = self._images[self._current_img_idx]
            if not right:
                px = px.transformed(QTransform().scale(-1, 1))
            self._char_label.setPixmap(px)

    def _toggle_movement(self):
        if self._move_timer.isActive():
            self._move_timer.stop()
            self._btn_play.setText("▶")
        else:
            self._move_timer.start()
            self._btn_play.setText("⏸")

    def _rotate_image(self):
        if not self._images:
            return
        next_idx = random.randint(0, len(self._images) - 1)
        while len(self._images) > 1 and next_idx == self._current_img_idx:
            next_idx = random.randint(0, len(self._images) - 1)
        self._current_img_idx = next_idx
        px = self._images[next_idx]
        if not self._facing_right:
            px = px.transformed(QTransform().scale(-1, 1))
        self._char_label.setPixmap(px)

    # ----------------------------------------------------------------- stopwatch

    def _on_tick(self, seconds: int):
        h = seconds // 3600
        m = (seconds % 3600) // 60
        s = seconds % 60
        self._time_label.setText(f"{h:02d}:{m:02d}:{s:02d}")

    # ----------------------------------------------------------------- events

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet(
            "QMenu { background: #2b2b2b; color: white; border: 1px solid #555; }"
            "QMenu::item:selected { background: #555; }"
        )
        if self._sw.running:
            act_t = QAction("⏸ 타이머 일시정지", self)
            act_t.triggered.connect(self._sw.pause)
        else:
            act_t = QAction("▶ 타이머 시작", self)
            act_t.triggered.connect(self._sw.start)
        act_reset = QAction("↺ 타이머 초기화", self)
        act_reset.triggered.connect(self._sw.reset)
        act_time = QAction("시간 숨기기" if self._show_timer else "시간 보이기", self)
        act_time.triggered.connect(self._toggle_timer_display)
        act_quit = QAction("✕ 종료", self)
        act_quit.triggered.connect(QApplication.quit)
        menu.addAction(act_t)
        menu.addAction(act_reset)
        menu.addSeparator()
        menu.addAction(act_time)
        menu.addSeparator()
        menu.addAction(act_quit)
        menu.exec_(event.globalPos())

    def _toggle_timer_display(self):
        self._show_timer = not self._show_timer
        self._time_label.setVisible(self._show_timer)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._drag_offset = event.globalPos() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self._dragging and event.buttons() & Qt.LeftButton:
            new_pos = event.globalPos() - self._drag_offset
            self.move(new_pos)
            self._pos_x = float(new_pos.x())
            self._pos_y = float(new_pos.y())

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = False
