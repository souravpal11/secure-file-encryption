from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from io import BytesIO

from api.encryption import encrypt_file_data, decrypt_file_data


app = FastAPI()


@app.get("/api")
def home():
    return {
        "message": "Secure File Encryption API is running!"
    }


@app.post("/api")
async def process_file(
    action: str = Form(...),
    file: UploadFile = File(...),
    password: str = Form(...)
):
    try:

        # =========================
        # ENCRYPT FILE
        # =========================
        if action == "encrypt":

            # Prevent encrypting an already encrypted file
            if file.filename.endswith(".encrypted"):
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "This file is already encrypted. "
                        "Please decrypt it before encrypting again."
                    )
                )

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

        # =========================
        # DECRYPT FILE
        # =========================
        elif action == "decrypt":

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

        # =========================
        # INVALID ACTION
        # =========================
        else:
            raise HTTPException(
                status_code=400,
                detail="Invalid action."
            )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )