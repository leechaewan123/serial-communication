import sqlite3

# 사용할 SQLite DB 파일
# 프로그램 실행 위치에 chat.db 파일이 생성됨
DB_NAME = "chat.db"


# 1. DB 초기화
# 프로그램 시작 시 DB와 테이블을 준비하는 함수
def init_db():

    # chat.db 데이터베이스에 연결
    conn = sqlite3.connect(DB_NAME)

    # SQL문을 실행하기 위한 cursor 생성
    cursor = conn.cursor()

    # chat_history 테이블이 없을 경우 생성
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # CREATE TABLE 작업을 DB에 반영
    conn.commit()

    # DB 연결 종료
    conn.close()


# 2. 채팅 메시지 저장
# sender와 message를 받아 DB에 저장
def save_message(sender, message):

    # DB 연결
    conn = sqlite3.connect(DB_NAME)

    # SQL문 실행을 위한 cursor 생성
    cursor = conn.cursor()

    # INSERT를 사용해서
    # sender와 message를 chat_history 테이블에 저장
    cursor.execute(
        """
        INSERT INTO chat_history (
            sender,
            message
        )
        VALUES (?, ?)
        """,
        (
            sender,
            message
        )
    )

    # INSERT한 내용을 실제 DB에 반영
    conn.commit()

    # DB 연결 종료
    conn.close()


# 3. 전체 채팅 기록 조회
# DB에 저장되어 있는 모든 메시지를 가져옴
def get_messages():

    # DB 연결
    conn = sqlite3.connect(DB_NAME)

    # SQL 실행을 위한 cursor 생성
    cursor = conn.cursor()

    # SELECT를 이용해서 전체 채팅 기록 조회
    # id가 작은 순서대로 조회하므로
    # 먼저 저장된 메시지부터 가져옴
    cursor.execute("""
        SELECT
            id,
            sender,
            message,
            created_at
        FROM chat_history
        ORDER BY id ASC
    """)

    # SELECT로 조회된 결과를 전부 가져와 messages에 저장
    messages = cursor.fetchall()

    # DB 연결 종료
    conn.close()

    # 조회한 메시지를 호출한 코드로 반환
    return messages


# 4. 특정 사용자의 채팅 기록 조회
def get_messages_by_sender(sender):

    # DB 연결
    conn = sqlite3.connect(DB_NAME)

    # SQL 실행을 위한 cursor 생성
    cursor = conn.cursor()

    # WHERE 조건을 사용해서
    # 전달받은 sender와 일치하는 메시지만 조회
    cursor.execute(
        """
        SELECT
            id,
            sender,
            message,
            created_at
        FROM chat_history
        WHERE sender = ?
        ORDER BY id ASC
        """,
        (sender,)
    )

    # 조회된 메시지를 전부 가져옴
    messages = cursor.fetchall()

    # DB 연결 종료
    conn.close()

    # 조회 결과 반환
    return messages


# 5. 전체 채팅 기록 삭제
def delete_all_messages():

    # DB 연결
    conn = sqlite3.connect(DB_NAME)

    # SQL 실행을 위한 cursor 생성
    cursor = conn.cursor()

    # chat_history 테이블의 모든 데이터 삭제
    # 테이블 자체를 삭제하는 것은 아님
    cursor.execute("""
        DELETE FROM chat_history
    """)

    # 삭제 내용을 실제 DB에 반영
    conn.commit()

    # DB 연결 종료
    conn.close()