from PyQt5.QtWidgets import QMessageBox
from PyQt5.QtCore import Qt


def show_hour_notification(hours: int):
    msg = QMessageBox()
    msg.setWindowTitle("집중 성공!")
    msg.setText(f"{hours}시간 집중을 성공하셨습니다!")
    msg.setInformativeText("잠깐 휴식을 취하세요.")
    msg.setWindowFlags(msg.windowFlags() | Qt.WindowStaysOnTopHint)
    msg.exec_()
