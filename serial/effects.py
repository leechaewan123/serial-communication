from PySide6.QtWidgets import QLabel
from PySide6.QtCore import QObject, QTimer


class EffectsManager(QObject):

    def __init__(self, target_widget):
        super().__init__(target_widget)

        # 이모지가 표시될 채팅 화면
        self.target = target_widget


    # 메시지 내용 확인
    def trigger(self, text):

        # 비
        if "비" in text:
            self.show_emoji("🌧️")

        # 눈
        if "눈" in text:
            self.show_emoji("❄️")

        # 퇴근
        if "퇴근" in text:
            self.show_emoji("😂")

        # ㅜㅜ
        if text.count("ㅜ") >= 2:
            self.show_emoji("😭")

        # 생일
        if "생일" in text:
            self.show_emoji("🎂")

        # 따봉
        if "따봉" in text:
            self.show_emoji("👍")


    # ----------------------------------------
    # 이모지 표시 공통 함수
    # ----------------------------------------

    def show_emoji(self, emoji):

        width = self.target.width()
        height = self.target.height()

        if width <= 0 or height <= 0:
            return

        # 이모지 생성
        emoji_label = QLabel(
            emoji,
            self.target
        )

        emoji_label.setStyleSheet("""
            QLabel {
                background: transparent;
                font-family: "Segoe UI Emoji";
                font-size: 100px;
            }
        """)

        emoji_label.adjustSize()

        # 화면 가운데 위치
        x = (
            width
            - emoji_label.width()
        ) // 2

        y = (
            height
            - emoji_label.height()
        ) // 2

        emoji_label.move(
            x,
            y
        )

        # 화면에 표시
        emoji_label.show()
        emoji_label.raise_()

        # 2.5초 후 제거
        QTimer.singleShot(
            2500,
            emoji_label.deleteLater
        )