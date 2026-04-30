from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict
import httpx
import json

from app.core.config import settings
from app.core.google_form_config import google_form_config

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Coconana API - A FastAPI based backend service",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Google Form configuration is loaded from app.core.google_form_config

# Define the expected form fields based on Their Form (Coal/Batubara tracking)
class GoogleFormSubmission(BaseModel):
    """
    Model for Google Form submission - Coal/Batubara tracking form
    Fields mapped to Their Form entry IDs
    """
    # [Scan QR] Nomor Lambung Dump Truck
    nomor_lambung: Optional[str] = None
    
    # Tipe Truk
    tipe_truk: Optional[str] = None
    
    # [Scan QR] ID & Nama Driver
    id_nama_driver: Optional[str] = None
    
    # Tanggal Batubara
    tanggal_batubara: Optional[str] = None
    
    # Jam Batubara
    jam_batubara: Optional[str] = None
    
    # Tonase Batubara
    tonase_batubara: Optional[str] = None

class LoginRequest(BaseModel):
    username: str
    password: str
    
@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Coconana API",
        "docs": "/api/docs",
        "redoc": "/api/redoc"
    }


@app.get("/api/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.post("/login")
async def login(data:LoginRequest):
    try:
        if data.username=="coco" and data.password=="nana":
            return {"message": "success"}
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error logging in: {str(e)}"
        ) 

@app.post("/submit")
async def submit_form(submission: GoogleFormSubmission):
    """
    Submit data to Google Form
    
    This endpoint maps your API fields to Google Form entry IDs.
    You need to configure the field mapping in app/core/google_form_config.py
    """
    try:
        # Convert the submission to a dictionary
        form_data = submission.dict(exclude_none=True)
        
        # Map your fields to Google Form entry IDs using configuration
        google_form_data: Dict[str, str] = {}
        
        for field_name, value in form_data.items():
            if field_name in google_form_config.FIELD_MAPPING:
                google_form_data[google_form_config.FIELD_MAPPING[field_name]] = str(value)
        
        # ===== HANDLE TANGGAL =====
        if submission.tanggal_batubara:
            y, m, d = submission.tanggal_batubara.split("-")
            google_form_data["entry.1793182708_year"] = y
            google_form_data["entry.1793182708_month"] = (int(m))  # penting!
            google_form_data["entry.1793182708_day"] = (int(d))

        # ===== HANDLE JAM =====
        if submission.jam_batubara:
            h, min = submission.jam_batubara.split(":")
            google_form_data["entry.1025273679_hour"] = (int(h))
            google_form_data["entry.1025273679_minute"] = (int(min))

        # ===== TONASE =====
        if submission.tonase_batubara:
            google_form_data["entry.2072434362"] = (int(submission.tonase_batubara))

        google_form_data["fvv"] = "1"
        google_form_data["pageHistory"] = "0,1"
        google_form_data["dlut"] = "1777522223816"
        google_form_data["fbzx"] = "-1904251912803270842"  # ambil dari inspect

        # ===== DEBUG: Print payload =====
        print("\n" + "="*50)
        print("PAYLOAD YANG DIKIRIM KE GOOGLE FORM:")
        print("="*50)
        for key, value in google_form_data.items():
            print(f"  {key}: {value}")
        print("="*50)
        print(f"Total fields: {len(google_form_data)}")
        print()
            
        async with httpx.AsyncClient() as client:
            response = await client.post(
                google_form_config.GOOGLE_FORM_URL,
                data=google_form_data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'}
            )
            
            if response.status_code == 200:
                print(f"Response status: {response.status_code}")
                print("Form submitted successfully!")
                return {
                    "status": "success",
                    "message": "Form submitted successfully",
                    "debug": {
                        "payload_sent": google_form_data,
                        "response_status": response.status_code
                    }
                }
            else:
                print(f"ERROR: Response status: {response.status_code}")
                print(f"Response body: {response.text[:500]}")
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to submit form: {response.text[:500]}"
                )
                
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error submitting form: {str(e)}"
        )

@app.post("/submit-raw")
async def submit_form_raw(data: dict):
    """
    Alternative endpoint that accepts any form data
    This is more flexible but less type-safe
    
    Example request:
    {
        "entry.714758676": "ABCD1234",
        "entry.1706503937": "Tronton",
        "entry.666491739": "DRV001 - Budi",
        "entry.1793182708": "2026-04-29",
        "entry.1025273679": "14:30",
        "entry.2072434362": "25.5"
    }
    """
    try:
        # Add required hidden fields for Google Forms
        form_data = data.copy()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                google_form_config.GOOGLE_FORM_URL,
                data=form_data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                follow_redirects=True
            )
            
            # Check if we got a successful response
            # Google Forms typically returns 200 with HTML content on success
            if response.status_code == 200:
                # Check if the response contains the confirmation message
                response_text = response.text.lower()
                if "terima kasih" in response_text or "thank you" in response_text or "submitted" in response_text:
                    return {
                        "status": "success",
                        "message": "Form submitted successfully"
                    }
                else:
                    # The form might have validation errors
                    return {
                        "status": "warning",
                        "message": "Form submission may have issues. Check the response.",
                        "status_code": response.status_code
                    }
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to submit form: {response.text[:500]}..."
                )
                
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error submitting form: {str(e)}"
        )
