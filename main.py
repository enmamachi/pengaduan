from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
import database
import re

app = FastAPI(title="Pengaduan Internal API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

class PengaduanCreate(BaseModel):
    cabang: str = Field(..., min_length=1, max_length=100)
    isi_pengaduan: str = Field(..., min_length=1, max_length=5000)
    email: Optional[EmailStr] = None

class PengaduanResponse(BaseModel):
    id: int
    cabang: str
    isi_pengaduan: str
    email: Optional[str]
    created_at: str
    ip_address: Optional[str]
    user_agent: Optional[str]

class SubmitResponse(BaseModel):
    success: bool
    ticket_id: Optional[str] = None
    message: Optional[str] = None

def sanitize_text(text: str) -> str:
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'[<>]', '', text)
    return text.strip()

def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"

@app.post("/api/pengaduan", response_model=SubmitResponse)
async def submit_pengaduan(
    data: PengaduanCreate,
    request: Request
):
    cabang = sanitize_text(data.cabang)
    isi = sanitize_text(data.isi_pengaduan)
    
    if not cabang:
        raise HTTPException(400, "Cabang tidak boleh kosong")
    if not isi:
        raise HTTPException(400, "Isi pengaduan tidak boleh kosong")
    
    ticket_id = database.create_pengaduan(
        cabang=cabang,
        isi_pengaduan=isi,
        email=data.email,
        ip_address=get_client_ip(request),
        user_agent=request.headers.get("User-Agent")
    )
    
    return SubmitResponse(
        success=True,
        ticket_id=f"TKT-{ticket_id:06d}",
        message="Pengaduan berhasil dikirim"
    )

@app.get("/api/pengaduan", response_model=List[PengaduanResponse])
async def list_pengaduan(limit: int = 100, offset: int = 0):
    if limit > 500:
        limit = 500
    return database.get_all_pengaduan(limit=limit, offset=offset)

@app.get("/")
async def root():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)