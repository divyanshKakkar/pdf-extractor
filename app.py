from fastapi import FastAPI, File, UploadFile, HTTPException, Header

from fastapi.responses import JSONResponse

import fitz  # PyMuPDF

import io

import re

API_KEY = "mysecretapikey"

app = FastAPI(title="High Accuracy PDF Extractor")

# Clean text for AI

def clean_text(text):

    text = re.sub(r"\n\s*\n", "\n", text)  

    text = re.sub(r"[ \t]+", " ", text)    

    return text.strip()

@app.post("/extract")

    async def extract_text(

        file: UploadFile = File(...),

        x_api_key: str = Header(None)

    ):

    # API security

    if x_api_key != API_KEY:

        raise HTTPException(status_code=401, detail="Invalid API Key")

    if not file.filename.lower().endswith(".pdf"):

        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    pdf_bytes = await file.read()

    if not pdf_bytes:

        raise HTTPException(status_code=400, detail="Empty PDF")

    try:

        # Read PDF

        pdf_stream = io.BytesIO(pdf_bytes)

        doc = fitz.open(stream=pdf_stream.read(), filetype="pdf")

        text_parts = []

        for page in doc:

            text = page.get_text("text")

            if text:

                text_parts.append(text)

        full_text = "\n".join(text_parts)

        full_text = clean_text(full_text)

        if not full_text:

            raise HTTPException(status_code=422, detail="No text found in PDF")

        return JSONResponse({"text": full_text})

    except Exception as e:

        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")
