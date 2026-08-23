from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from io import BytesIO

from api.encryption import encrypt_file_data, decrypt_file_data


app = FastAPI(
    title="Secure File Encryption API",
    description="Encrypt and decrypt files securely using AES-256-GCM",
    version="1.0.0"
)


@app.get("/api")
def home():
    return {
        "message": "Secure File Encryption API is running!"
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/api/encrypt")
async def encrypt_file(
    file: UploadFile = File(...),
    password: str = Form(...)
):
    try:
        file_data = await file.read()

        encrypted_data = encrypt_file_data(
            file_data,
            file.filename,
            password
        )

        filename = f"{file.filename}.encrypted"

        return StreamingResponse(
            BytesIO(encrypted_data),
            media_type="application/octet-stream",
            headers={
                "Content-Disposition":
                f'attachment; filename="{filename}"'
            }
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.post("/api/decrypt")
async def decrypt_file(
    file: UploadFile = File(...),
    password: str = Form(...)
):
    try:
        encrypted_data = await file.read()

        decrypted_data, original_filename = decrypt_file_data(
            encrypted_data,
            password
        )

        return StreamingResponse(
            BytesIO(decrypted_data),
            media_type="application/octet-stream",
            headers={
                "Content-Disposition":
                f'attachment; filename="{original_filename}"'
            }
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong during decryption."
        )