import sys
import os
from PyQt5.QtWidgets import QApplication
from pet_window import PetWindow


def create_desktop_shortcut():
    """바탕화면에 단축아이콘(.lnk) 자동 생성"""
    try:
        import winshell
        desktop = winshell.desktop()
    except ImportError:
        # winshell 없으면 직접 경로 계산
        desktop = os.path.join(os.path.expanduser("~"), "OneDrive", "바탕 화면")
        if not os.path.exists(desktop):
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")

    shortcut_path = os.path.join(desktop, "잠만보 타이머.lnk")
    if os.path.exists(shortcut_path):
        return  # 이미 존재하면 건너뜀

    try:
        import win32com.client
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(shortcut_path)
        shortcut.TargetPath = sys.executable
        shortcut.Arguments = f'"{os.path.abspath(__file__)}"'
        shortcut.WorkingDirectory = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(os.path.dirname(__file__), "resources", "snorlax_1.png")
        if os.path.exists(icon_path):
            shortcut.IconLocation = icon_path
        shortcut.Description = "잠만보 데스크톱 펫 타이머"
        shortcut.save()
        print(f"단축아이콘 생성됨: {shortcut_path}")
    except Exception as e:
        print(f"단축아이콘 생성 실패 (수동으로 만들어주세요): {e}")


def main():
    create_desktop_shortcut()
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    window = PetWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
