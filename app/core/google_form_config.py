from pydantic_settings import BaseSettings
from typing import Dict


class GoogleFormConfig(BaseSettings):
    """Google Form configuration settings"""
    
    # Google Form URL (formResponse endpoint, not viewform)
    # Their Form - Coal/Batubara tracking form
    GOOGLE_FORM_URL: str = "https://docs.google.com/forms/d/e/1FAIpQLSe6iGOEcCkVCWzr0NYZKY50t8TZNtP79UeTWRkAsTLqdhnbQw/formResponse"
    
    # Field mapping: maps your API field names to Google Form entry IDs
    # Based on form.md - Their Form entry IDs
    FIELD_MAPPING: Dict[str, str] = {
        # [Scan QR] Nomor Lambung Dump Truck
        "nomor_lambung": "entry.714758676",
        
        # Tipe Truk
        "tipe_truk": "entry.1706503937",
        
        # [Scan QR] ID & Nama Driver
        "id_nama_driver": "entry.666491739",
        
        # Tanggal Batubara
        # "tanggal_batubara": "entry.1793182708",
        
        # # Jam Batubara
        # "jam_batubara": "entry.1025273679",
        
        # # Tonase Batubara
        # "tonase_batubara": "entry.2072434362",
    }
    
    class Config:
        env_file = ".env"
        case_sensitive = True


google_form_config = GoogleFormConfig()
