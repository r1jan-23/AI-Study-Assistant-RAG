from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException
)

import os

from Backend.Services.document_service import (
    ingest_pdf
)

router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)


@router.post("/")
async def upload_pdf(
    file: UploadFile = File(...)
):

    try:

        upload_dir = "Backend/Uploads"

        os.makedirs(
            upload_dir,
            exist_ok=True
        )

        file_path = os.path.join(
            upload_dir,
            file.filename
        )

        with open(
            file_path,
            "wb"
        ) as f:

            f.write(
                await file.read()
            )

        ingest_pdf(
            file_path
        )

        return {
            "message":
            "PDF processed successfully"
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )