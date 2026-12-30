import sys
import socket
import threading

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Signal

from chat_ui import ChatUI

from db import (
    init_db,
    save_message,
    get_messages
)


class ChatWindow(ChatUI):

    # 서버에서 받은 메시지를 GUI로 전달
    # sender, message
    received_signal = Signal(str, str)


    def __init__(self):
        super().__init__()

        # DB 준비
        init_db()

        # ==========================================
        # 내 사용자 이름
        # ==========================================
        self.my_name = "이채완"

        # TCP 서버 정보
        self.server_ip = "192.168.100.10"
        self.server_port = 8000

        # TCP 소켓
        self.sock = None

        # 프로그램 실행 상태
        self.running = True


        # 이전 채팅 불러오기
        self.load_chat_history()


        # TCP 연결 버튼
        self.tcp_connect_button.clicked.connect(
            self.connect_tcp
        )

        # 전송 버튼
        self.send_button.clicked.connect(
            self.send_message
        )

        # Enter 전송
        self.message_input.returnPressed.connect(
            self.send_message
        )

        # 종료 버튼
        self.exit_button.clicked.connect(
            self.close
        )

        # 서버에서 받은 메시지 → GUI 처리
        self.received_signal.connect(
            self.handle_received_message
        )


    # ==================================================
    # TCP 서버 연결
    # ==================================================
    def connect_tcp(self):

        # 이미 연결된 경우
        if self.sock is not None:
            return

        try:

            # IPv4 TCP 소켓 생성
            self.sock = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            # 서버 연결
            self.sock.connect(
                (
                    self.server_ip,
                    self.server_port
                )
            )

            # ==========================================
            # 연결 직후 서버에 내 이름 전송
            # ==========================================
            self.sock.sendall(
                self.my_name.encode("utf-8")
            )

            # TCP 연결 상태 표시
            self.update_tcp_status(
                "TCP 연결 완료",
                True
            )

            # 서버 데이터 수신 Thread
            threading.Thread(
                target=self.receive_message,
                daemon=True
            ).start()


        except Exception as e:

            self.sock = None

            self.update_tcp_status(
                "TCP 연결 실패",
                False
            )

            print(
                "TCP 연결 오류:",
                e
            )


    # ==================================================
    # TCP 서버 데이터 수신
    # ==================================================
    def receive_message(self):

        while self.running:

            try:

                # 서버에서 데이터 수신
                data = self.sock.recv(1024)

                # 서버 연결 종료
                if not data:
                    break

                # bytes → 문자열
                received_data = data.decode(
                    "utf-8"
                ).strip()

                print(
                    "서버 수신:",
                    received_data
                )


                # ==========================================
                # "이름: 메시지" 분리
                #
                # 예:
                # 이채완: 안녕하세요
                #
                # sender = "이채완"
                # msg    = "안녕하세요"
                # ==========================================

                sender, separator, msg = received_data.partition(": ")


                # ": "가 없는 잘못된 데이터
                if not separator:
                    sender = "SERVER"
                    msg = received_data.strip()
                else:
                    sender = sender.strip()
                    msg = msg.strip()


                # ==========================================
                # GUI Thread로 전달
                # ==========================================

                self.received_signal.emit(
                    sender,
                    msg
                )


            except Exception as e:

                if self.running:

                    print(
                        "TCP 수신 오류:",
                        e
                    )

                break


    # ==================================================
    # 서버에서 받은 메시지 처리
    # ==================================================
    def handle_received_message(
        self,
        sender,
        message
    ):

        # ==========================================
        # 내가 보낸 메시지가 서버에서 다시 돌아온 경우
        # ==========================================
        if sender == self.my_name:

            print(
                "내 메시지 서버 Echo:",
                sender,
                message
            )

            # send_message()에서 이미
            # 화면 / DB에 저장했으므로
            # 다시 표시하지 않음
            return


        # ==========================================
        # 상대방이 보낸 메시지
        # ==========================================

        # DB 저장
        save_message(
            sender,
            message
        )

        # GUI 왼쪽에 표시
        self.show_received_message(
            sender,
            message
        )


    # ==================================================
    # 내가 메시지 전송
    # ==================================================
    def send_message(self):

        # 입력창 메시지 가져오기
        message = self.message_input.text().strip()

        # 빈 메시지는 전송하지 않음
        if not message:
            return

        # 서버 연결 전
        if self.sock is None:

            self.update_tcp_status(
                "TCP 연결 안 됨",
                False
            )

            return


        try:

            # ======================================
            # 실제 TCP 채팅 전송
            # ======================================
            self.sock.sendall(
                message.encode("utf-8")
            )


            # ======================================
            # 내가 보낸 메시지 DB 저장
            # ======================================
            save_message(
                self.my_name,
                message
            )


            # ======================================
            # 내 화면 오른쪽에 표시
            # ======================================
            self.show_my_message(
                self.my_name,
                message
            )


            # 입력창 초기화
            self.message_input.clear()


        except Exception as e:

            print(
                "TCP 전송 오류:",
                e
            )


    # ==================================================
    # 이전 채팅 불러오기
    # ==================================================
    def load_chat_history(self):

        messages = get_messages()

        for chat in messages:

            sender = chat[1]
            message = chat[2]

            # 내가 보낸 메시지
            if sender == self.my_name:

                self.show_my_message(
                    sender,
                    message,
                    play_effect=False
                )

            # 상대방 메시지
            else:

                self.show_received_message(
                    sender,
                    message,
                    play_effect=False
                )


    # ==================================================
    # TCP 연결 상태 표시
    # ==================================================
    def update_tcp_status(
        self,
        message,
        connected
    ):

        self.tcp_status.setText(
            "● " + message
        )

        # 연결 성공
        if connected:

            self.tcp_status.setStyleSheet(
                "border: none; color: #16A34A;"
            )

        # 연결 실패
        else:

            self.tcp_status.setStyleSheet(
                "border: none; color: #EF4444;"
            )


    # ==================================================
    # 프로그램 종료
    # ==================================================
    def closeEvent(
        self,
        event
    ):

        self.running = False

        if self.sock is not None:

            try:
                self.sock.close()

            except:
                pass

            self.sock = None

        event.accept()


# ======================================================
# 프로그램 실행
# ======================================================

app = QApplication(
    sys.argv
)

window = ChatWindow()

window.show()

sys.exit(
    app.exec()
)