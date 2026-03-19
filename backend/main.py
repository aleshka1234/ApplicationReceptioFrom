from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from typing import List
import io
from openpyxl import Workbook
import uvicorn

from backend.database import Base, engine, get_db
from backend import models, schemas, captcha, admin_auth


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Request Form Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="frontend", html=True), name="static")


@app.get("/")
def read_root():
    return FileResponse("frontend/index.html")


@app.get("/admin")
def read_admin():
    return FileResponse("frontend/admin.html")


@app.get("/api/captcha", response_model=schemas.CaptchaOut)
def get_captcha():
    return captcha.generate_captcha()


@app.post("/api/requests", response_model=schemas.RequestOut, status_code=status.HTTP_201_CREATED)
def create_request(
    payload: schemas.RequestCreate,
    db: Session = Depends(get_db),
):
    if not captcha.verify_captcha(payload.captcha_id, payload.captcha_answer):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Неверная капча")

    db_request = models.Request(
        full_name=payload.full_name,
        email=payload.email,
        phone=payload.phone,
        comment=payload.comment,
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request


@app.post("/api/admin/login", response_model=schemas.TokenOut)
def admin_login(credentials: schemas.AdminLogin):
    token = admin_auth.authenticate(credentials.username, credentials.password)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный логин или пароль")
    return schemas.TokenOut(access_token=token)


@app.get("/api/admin/requests", response_model=List[schemas.RequestOut])
def list_requests(
    db: Session = Depends(get_db),
    _: str = Depends(admin_auth.require_admin),
):
    return db.query(models.Request).order_by(models.Request.created_at.desc()).all()


@app.get("/api/admin/requests/export")
def export_requests(
    db: Session = Depends(get_db),
    _: str = Depends(admin_auth.require_admin),
):
    requests = db.query(models.Request).order_by(models.Request.created_at.desc()).all()

    wb = Workbook()
    ws = wb.active
    ws.title = "Requests"

    ws.append(["ID", "Дата создания", "ФИО", "Email", "Телефон", "Комментарий"])
    for r in requests:
        ws.append([r.id, r.created_at, r.full_name, r.email, r.phone, r.comment])

    stream = io.BytesIO()
    wb.save(stream)
    stream.seek(0)

    headers = {
        "Content-Disposition": 'attachment; filename="requests.xlsx"'
    }

    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)