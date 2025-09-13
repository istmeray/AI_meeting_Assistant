# server1-whisper/database.py

import mysql.connector
from mysql.connector import Error
import uuid
from datetime import datetime
import json

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host='118.67.131.22',
                port=3306,
                user='fisaai',
                password='Woorifisa!4',
                database='ai_team_5'
            )
            print("MySQL 데이터베이스 연결 성공")
        except Error as e:
            print(f"MySQL 연결 오류: {e}")

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("MySQL 연결 종료")

    def _ensure_connection(self):
        if self.connection is None or not self.connection.is_connected():
            self.connect()

    def _get_cursor(self, dictionary: bool = False):
        self._ensure_connection()
        return self.connection.cursor(dictionary=dictionary, buffered=True)

    # 회의 정보 저장
    def save_meeting(self, title, meeting_date, stt_text, duration_minutes=0):
        try:
            cursor = self._get_cursor()
            meeting_id = str(uuid.uuid4())
            
            query = """
            INSERT INTO meetings (meeting_id, title, meeting_date, stt_text, duration_minutes)
            VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (meeting_id, title, meeting_date, stt_text, duration_minutes))
            self.connection.commit()
            return meeting_id
        except Error as e:
            print(f"회의 정보 저장 오류: {e}")
            return None

    # 관련 문서 저장
    def save_related_documents(self, meeting_id, documents):
        try:
            cursor = self._get_cursor()
            for doc in documents:
                document_id = str(uuid.uuid4())
                query = """
                INSERT INTO related_documents 
                (document_id, meeting_id, document_title, document_file_path, similarity_score)
                VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(query, (
                    document_id,
                    meeting_id,
                    doc['title'],
                    doc['file_path'],
                    doc['score']
                ))
            self.connection.commit()
            return True
        except Error as e:
            print(f"관련 문서 저장 오류: {e}")
            return False

    # 핵심 인사이트 저장
    def save_key_insights(self, meeting_id, insights):
        try:
            cursor = self._get_cursor()
            insight_id = str(uuid.uuid4())
            query = """
            INSERT INTO key_insights (insight_id, meeting_id, insight_text)
            VALUES (%s, %s, %s)
            """
            cursor.execute(query, (insight_id, meeting_id, json.dumps(insights)))
            self.connection.commit()
            return True
        except Error as e:
            print(f"핵심 인사이트 저장 오류: {e}")
            return False

    # 최종 보고서 저장
    def save_final_report(self, meeting_id, report_content):
        try:
            cursor = self._get_cursor()
            report_id = str(uuid.uuid4())
            query = """
            INSERT INTO final_reports (report_id, meeting_id, report_content)
            VALUES (%s, %s, %s)
            """
            cursor.execute(query, (report_id, meeting_id, report_content))
            self.connection.commit()
            return True
        except Error as e:
            print(f"최종 보고서 저장 오류: {e}")
            return False

    # 회의 히스토리 조회
    def get_meeting_history(self, meeting_id):
        try:
            cursor = self._get_cursor(dictionary=True)
            
            # 회의 기본 정보 조회
            meeting_query = "SELECT * FROM meetings WHERE meeting_id = %s"
            cursor.execute(meeting_query, (meeting_id,))
            meeting = cursor.fetchone()

            if not meeting:
                return None

            # 관련 문서 조회
            docs_query = "SELECT * FROM related_documents WHERE meeting_id = %s"
            cursor.execute(docs_query, (meeting_id,))
            documents = cursor.fetchall()

            # 핵심 인사이트 조회
            insights_query = "SELECT * FROM key_insights WHERE meeting_id = %s"
            cursor.execute(insights_query, (meeting_id,))
            insights = cursor.fetchall()

            # 최종 보고서 조회
            report_query = "SELECT * FROM final_reports WHERE meeting_id = %s"
            cursor.execute(report_query, (meeting_id,))
            report = cursor.fetchone()

            return {
                'meeting': meeting,
                'documents': documents,
                'insights': insights,
                'report': report
            }
        except Error as e:
            print(f"회의 히스토리 조회 오류: {e}")
            return None

    # 모든 회의 목록 조회 (히스토리용)
    def get_all_meetings(self):
        try:
            cursor = self._get_cursor(dictionary=True)
            query = """
            SELECT meeting_id, title, meeting_date, created_at, duration_minutes 
            FROM meetings 
            ORDER BY meeting_date DESC
            """
            cursor.execute(query)
            return cursor.fetchall()
        except Error as e:
            print(f"회의 목록 조회 오류: {e}")
            return None