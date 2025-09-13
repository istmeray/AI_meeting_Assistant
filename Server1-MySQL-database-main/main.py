# server1-database/main.py

from fastapi import FastAPI, UploadFile, File, Form, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import httpx
import json
from database import DatabaseManager
import asyncio
from typing import Dict, Optional
import uuid

app = FastAPI()

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 서버2 API 엔드포인트
SERVER2_URL = "http://localhost:8001"

# 데이터베이스 매니저 인스턴스
db = DatabaseManager()

# WebSocket 연결을 저장할 딕셔너리
active_connections: Dict[str, WebSocket] = {}

# STT 처리 함수
async def process_stt(audio_file):
    # 실제 STT 처리 로직을 구현하거나 더미 텍스트 반환
    # 여기서는 간단히 더미 텍스트를 반환
    return "회의 녹음 내용 텍스트"

@app.post("/api/meeting/upload")
async def upload_meeting(
    audio_file: UploadFile = File(...),
    title: str = Form(...),
    meeting_date: str = Form(...),
    duration_minutes: Optional[int] = Form(0)  # 회의 시간(분) 파라미터 추가
):
    try:
        # 1. STT 변환
        stt_text = await process_stt(audio_file)
        
        # 2. MySQL에 회의 정보 저장
        meeting_id = db.save_meeting(
            title=title,
            meeting_date=datetime.fromisoformat(meeting_date),
            stt_text=stt_text,
            duration_minutes=duration_minutes  # 회의 시간(분) 저장
        )

        # 3. 서버2로 STT 텍스트와 회의 정보 전송
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{SERVER2_URL}/api/process",
                json={
                    "meeting_id": meeting_id,
                    "stt_text": stt_text,
                    "title": title,
                    "meeting_date": meeting_date,
                    "duration_minutes": duration_minutes  # 회의 시간(분) 전송
                }
            )

        return {
            "meeting_id": meeting_id,
            "stt_text": stt_text,
            "duration_minutes": duration_minutes  # 응답에 회의 시간(분) 포함
        }

    except Exception as e:
        return {"error": str(e)}

@app.websocket("/ws/{meeting_id}")
async def websocket_endpoint(websocket: WebSocket, meeting_id: str):
    await websocket.accept()
    active_connections[meeting_id] = websocket
    try:
        while True:
            # 클라이언트로부터의 메시지 대기
            data = await websocket.receive_text()
            # 필요한 경우 클라이언트로부터의 메시지 처리
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        if meeting_id in active_connections:
            del active_connections[meeting_id]

@app.post("/api/webhook/documents")
async def receive_documents(meeting_id: str, documents: dict):
    try:
        # MySQL에 관련 문서 저장
        db.save_related_documents(meeting_id, documents["documents"])
        
        # WebSocket을 통해 프론트엔드로 전달
        if meeting_id in active_connections:
            await active_connections[meeting_id].send_json({
                "type": "documents",
                "data": documents["documents"]
            })
        
        return {"status": "success"}
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/webhook/insights")
async def receive_insights(meeting_id: str, insights: dict):
    try:
        # MySQL에 핵심 인사이트 저장
        db.save_key_insights(meeting_id, insights["insights"])
        
        # WebSocket을 통해 프론트엔드로 전달
        if meeting_id in active_connections:
            await active_connections[meeting_id].send_json({
                "type": "insights",
                "data": insights["insights"]
            })
        
        return {"status": "success"}
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/webhook/report")
async def receive_report(meeting_id: str, report: dict):
    try:
        # MySQL에 최종 보고서 저장
        db.save_final_report(meeting_id, report["report"])
        
        # WebSocket을 통해 프론트엔드로 전달
        if meeting_id in active_connections:
            await active_connections[meeting_id].send_json({
                "type": "report",
                "data": report["report"]
            })
        
        return {"status": "success"}
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/meeting/{meeting_id}")
async def get_meeting(meeting_id: str):
    try:
        meeting_data = db.get_meeting_history(meeting_id)
        if not meeting_data:
            return {"error": "Meeting not found"}
        return meeting_data
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/meetings")
async def get_all_meetings():
    try:
        meetings = db.get_all_meetings()
        return {"meetings": meetings}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)