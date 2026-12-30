from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QFrame,
    QSizePolicy,
    QDialog,
    QTextEdit,
    QComboBox
)

from PySide6.QtCore import Qt, QTimer

from db import get_messages
from effects import EffectsManager


class ChatUI(QWidget):

    def __init__(self):
        super().__init__()

        # 창 설정
        self.setWindowTitle("Serial / TCP Chat")
        self.resize(700, 830)
        self.setMinimumSize(550, 650)

        self.setStyleSheet("""
            QWidget {
                background-color: white;
                color: black;
                font-family: "Malgun Gothic";
                font-size: 14px;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)


        # =================================================
        # 상단 영역
        # =================================================
        header = QFrame()
        header.setFixedHeight(155)
        header.setStyleSheet(
            "border: 1px solid #CCCCCC;"
        )

        header_layout = QHBoxLayout(header)

        left_layout = QVBoxLayout()
        left_layout.setSpacing(5)


        # 제목
        title = QLabel("Serial / TCP Chat")

        title.setStyleSheet("""
            border: none;
            font-size: 20px;
            font-weight: bold;
        """)

        left_layout.addWidget(title)


        # =================================================
        # COM 연결
        # =================================================
        com_layout = QHBoxLayout()

        self.port_combo = QComboBox()

        self.port_combo.addItems([
            "COM1",
            "COM2",
            "COM3",
            "COM4"
        ])

        self.port_combo.setFixedSize(
            100,
            30
        )


        self.connect_button = self.make_button(
            "COM 연결",
            "#2563EB",
            90,
            30
        )


        com_layout.addWidget(
            self.port_combo
        )

        com_layout.addWidget(
            self.connect_button
        )

        com_layout.addStretch()

        left_layout.addLayout(
            com_layout
        )


        # =================================================
        # COM 상태 + Baudrate
        # =================================================
        status_layout = QHBoxLayout()


        self.status = QLabel(
            "● COM 연결 안 됨"
        )

        self.status.setStyleSheet(
            "border: none; color: #6B7280;"
        )


        baudrate_label = QLabel(
            "Baudrate"
        )

        baudrate_label.setStyleSheet(
            "border: none;"
        )


        self.baudrate_combo = QComboBox()

        self.baudrate_combo.addItems([
            "2400",
            "4800",
            "9600",
            "19200",
            "38400",
            "57600"
        ])

        self.baudrate_combo.setCurrentText(
            "9600"
        )

        self.baudrate_combo.setFixedSize(
            100,
            28
        )


        status_layout.addWidget(
            self.status
        )

        status_layout.addWidget(
            baudrate_label
        )

        status_layout.addWidget(
            self.baudrate_combo
        )

        status_layout.addStretch()

        left_layout.addLayout(
            status_layout
        )


        # =================================================
        # TCP 연결
        # IP / PORT 화면 표시 제거
        # =================================================
        tcp_layout = QHBoxLayout()


        self.tcp_status = QLabel(
            "● TCP 연결 안 됨"
        )

        self.tcp_status.setStyleSheet(
            "border: none; color: #6B7280;"
        )


        self.tcp_connect_button = self.make_button(
            "TCP 연결",
            "#16A34A",
            90,
            30
        )


        tcp_layout.addWidget(
            self.tcp_status
        )

        tcp_layout.addWidget(
            self.tcp_connect_button
        )

        tcp_layout.addStretch()

        left_layout.addLayout(
            tcp_layout
        )


        # =================================================
        # 채팅 기록 / 종료 버튼
        # =================================================
        self.history_button = self.make_button(
            "채팅 기록",
            "#6B7280",
            100,
            60
        )


        self.exit_button = self.make_button(
            "종료",
            "#EF4444",
            100,
            60
        )


        header_layout.addLayout(
            left_layout
        )

        header_layout.addStretch()

        header_layout.addWidget(
            self.history_button
        )

        header_layout.addWidget(
            self.exit_button
        )


        main_layout.addWidget(
            header
        )


        # =================================================
        # 채팅 영역
        # =================================================
        self.chat_widget = QWidget()

        self.chat_widget.setStyleSheet(
            "background-color: #F7F7F7;"
        )


        self.chat_layout = QVBoxLayout(
            self.chat_widget
        )

        self.chat_layout.setContentsMargins(
            20,
            20,
            20,
            20
        )

        self.chat_layout.setSpacing(
            15
        )

        # 아래에서부터 채팅 쌓기
        self.chat_layout.addStretch()


        # 스크롤 영역
        self.scroll = QScrollArea()

        self.scroll.setWidgetResizable(
            True
        )

        self.scroll.setWidget(
            self.chat_widget
        )

        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )


        main_layout.addWidget(
            self.scroll,
            1
        )


        # 이벤트 효과
        self.effects = EffectsManager(
            self.scroll.viewport()
        )


        # =================================================
        # 하단 메시지 입력
        # =================================================
        bottom = QFrame()

        bottom.setFixedHeight(
            80
        )

        bottom_layout = QHBoxLayout(
            bottom
        )


        self.message_input = QLineEdit()

        self.message_input.setPlaceholderText(
            "메시지를 입력하세요"
        )

        self.message_input.setFixedHeight(
            52
        )


        self.send_button = self.make_button(
            "전송",
            "#2563EB",
            115,
            52
        )


        bottom_layout.addWidget(
            self.message_input
        )

        bottom_layout.addWidget(
            self.send_button
        )


        main_layout.addWidget(
            bottom
        )


        # 채팅 기록 버튼
        self.history_button.clicked.connect(
            self.show_chat_history
        )


    # =====================================================
    # 공통 버튼 생성
    # =====================================================
    def make_button(
        self,
        text,
        color,
        width,
        height
    ):

        button = QPushButton(
            text
        )

        button.setFixedSize(
            width,
            height
        )

        button.setCursor(
            Qt.PointingHandCursor
        )

        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 7px;
                font-weight: bold;
            }}
        """)

        return button


    # =====================================================
    # 내가 보낸 메시지
    # =====================================================
    def show_my_message(
        self,
        name,
        text,
        play_effect=True
    ):

        self.add_message(
            name,
            text,
            True
        )

        if play_effect:
            self.effects.trigger(
                text
            )


    # =====================================================
    # 받은 메시지
    # =====================================================
    def show_received_message(
        self,
        name,
        text,
        play_effect=True
    ):

        self.add_message(
            name,
            text,
            False
        )

        if play_effect:
            self.effects.trigger(
                text
            )


    # =====================================================
    # 말풍선 공통 생성
    # =====================================================
    def add_message(
        self,
        name,
        text,
        is_me
    ):

        message_layout = QVBoxLayout()

        message_layout.setSpacing(
            4
        )


        # 이름
        name_label = QLabel(
            name
        )

        name_label.setStyleSheet("""
            background: transparent;
            border: none;
            color: #555555;
            font-size: 12px;
            font-weight: bold;
        """)


        # 메시지
        message = QLabel(
            text
        )

        message.setWordWrap(
            True
        )

        message.setMaximumWidth(
            500
        )

        message.setSizePolicy(
            QSizePolicy.Preferred,
            QSizePolicy.Minimum
        )


        # 내가 보낸 메시지
        if is_me:

            name_label.setAlignment(
                Qt.AlignRight
            )

            message.setStyleSheet("""
                background-color: #2563EB;
                color: white;
                border-radius: 8px;
                padding: 9px 12px;
            """)


        # 받은 메시지
        else:

            message.setStyleSheet("""
                background-color: white;
                color: black;
                border: 1px solid #D1D5DB;
                border-radius: 8px;
                padding: 9px 12px;
            """)


        message_layout.addWidget(
            name_label
        )

        message_layout.addWidget(
            message
        )


        row_layout = QHBoxLayout()


        # 내 메시지 → 오른쪽
        if is_me:

            row_layout.addStretch()

            row_layout.addLayout(
                message_layout
            )


        # 받은 메시지 → 왼쪽
        else:

            row_layout.addLayout(
                message_layout
            )

            row_layout.addStretch()


        self.chat_layout.insertLayout(
            self.chat_layout.count() - 1,
            row_layout
        )


        self.scroll_bottom()


    # =====================================================
    # 채팅 기록 보기
    # =====================================================
    def show_chat_history(self):

        messages = get_messages()


        dialog = QDialog(
            self
        )

        dialog.setWindowTitle(
            "채팅 기록"
        )

        dialog.resize(
            600,
            500
        )


        layout = QVBoxLayout(
            dialog
        )


        title = QLabel(
            "저장된 채팅 기록"
        )

        title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )

        layout.addWidget(
            title
        )


        history_text = QTextEdit()

        history_text.setReadOnly(
            True
        )


        if not messages:

            history_text.setPlainText(
                "저장된 채팅 기록이 없습니다."
            )


        else:

            history = ""


            for chat in messages:

                sender = chat[1]
                message = chat[2]
                created_at = chat[3]


                history += (
                    f"[{created_at}] "
                    f"{sender} : "
                    f"{message}\n"
                )


            history_text.setPlainText(
                history
            )


        layout.addWidget(
            history_text
        )


        close_button = QPushButton(
            "닫기"
        )

        close_button.clicked.connect(
            dialog.close
        )

        layout.addWidget(
            close_button
        )


        dialog.exec()


    # =====================================================
    # 자동 스크롤
    # =====================================================
    def scroll_bottom(self):

        QTimer.singleShot(
            50,
            self.move_scroll_to_bottom
        )


    def move_scroll_to_bottom(self):

        bar = self.scroll.verticalScrollBar()

        bar.setValue(
            bar.maximum()
        )