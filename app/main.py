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
    Submit data to Google Form with multiple pages - FIXED double submission
    """
    try:
        async with httpx.AsyncClient() as client:
            # ===== STEP 1: Navigate to page 2 (DON'T submit) =====
            # Only send minimal data to move to next page
            page1_nav: Dict[str, str] = {}
            
            # Just need these to progress to page 2
            page1_nav["fvv"] = "1"
            page1_nav["pageHistory"] = "0"
            page1_nav["fbzx"] = "-1904251912803270842"
            page1_nav["continue"] = "1"  # This says "go to next page" without submitting
            
            # Optionally include page 1 fields so they're available for page 2
            for field_name in ["nomor_lambung", "tipe_truk", "id_nama_driver"]:
                value = getattr(submission, field_name, None)
                if value and field_name in google_form_config.FIELD_MAPPING:
                    page1_nav[google_form_config.FIELD_MAPPING[field_name]] = str(value)
            
            print("\n" + "="*50)
            print("STEP 1: NAVIGATE TO PAGE 2")
            print("="*50)
            for key, value in page1_nav.items():
                print(f"  {key}: {value}")
            
            # This just loads page 2, doesn't submit
            response1 = await client.post(
                google_form_config.GOOGLE_FORM_URL,
                data=page1_nav,
                headers={'Content-Type': 'application/x-www-form-urlencoded'}
            )
            
            print(f"Navigation response status: {response1.status_code}")
            
            # ===== STEP 2: SINGLE FINAL SUBMISSION with ALL fields =====
            # Wait a tiny bit to ensure Google registers the page transition
            import asyncio
            await asyncio.sleep(0.5)
            
            final_data: Dict[str, str] = {}
            
            # ALL PAGE 1 FIELDS
            for field_name in ["nomor_lambung", "tipe_truk", "id_nama_driver"]:
                value = getattr(submission, field_name, None)
                if value and field_name in google_form_config.FIELD_MAPPING:
                    final_data[google_form_config.FIELD_MAPPING[field_name]] = str(value)
            
            # ALL PAGE 2 FIELDS
            if submission.tanggal_batubara:
                y, m, d = submission.tanggal_batubara.split("-")
                final_data["entry.1793182708_year"] = y
                final_data["entry.1793182708_month"] = str(int(m))
                final_data["entry.1793182708_day"] = str(int(d))
            
            if submission.jam_batubara:
                h, minute = submission.jam_batubara.split(":")
                final_data["entry.1025273679_hour"] = str(int(h))
                final_data["entry.1025273679_minute"] = str(int(minute))
            
            if submission.tonase_batubara:
                final_data["entry.2072434362"] = str(submission.tonase_batubara)
            
            # Final submission fields
            final_data["fvv"] = "1"
            final_data["pageHistory"] = "0,1"
            final_data["fbzx"] = "-1904251912803270842"
            final_data["draftResponse"] = "[]"
            final_data["submit"] = "Kirim"  # The submit button text
            
            print("\n" + "="*50)
            print("STEP 2: FINAL SUBMISSION (ALL FIELDS)")
            print("="*50)
            for key, value in final_data.items():
                print(f"  {key}: {value}")
            print("="*50)
            
            # ONE SINGLE FINAL SUBMISSION
            response_final = await client.post(
                google_form_config.GOOGLE_FORM_URL,
                data=final_data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                cookies=response1.cookies  # Keep session from navigation
            )
            
            print(f"Final response status: {response_final.status_code}")
            print(f"Final response URL: {response_final.url}")
            
            if response_final.status_code == 200 and "formResponse" in str(response_final.url):
                return {
                    "status": "success",
                    "message": "Form submitted once with all 6 fields!",
                    "submission_count": 1
                }
            else:
                return {
                    "status": "check",
                    "message": "Check Google Sheets - should have only 1 new row",
                    "response_url": str(response_final.url)
                }
                
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error: {str(e)}"
        )

# SOLVE MULTI PAGE SUBMISSION
# The Winning Recipe for Multi-Page Google Forms:
# Step 1 - Navigate: Send minimal data with "continue": "1" to move to the next page
# Step 2 - Submit Everything: Send ALL fields from ALL pages in one final POST
# Keep the session: Pass cookies between requests
# Don't forget: "pageHistory": "0,1" for the final submission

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
