import pdfplumber
import requests
import io
import re
from urllib.parse import urlparse

# Define explicit engineering constraints for the incoming payload
MAX_FILE_SIZE = 15 * 1024 * 1024  # Hard-cap at 15 MB
ALLOWED_DOMAINS = ['www.mumresults.in', 'mumresults.in']

def is_safe_url(url):
    """
    SECURITY FIX 2: SSRF PROTECTOR
    Validates that the incoming URL target explicitly belongs to the 
    trusted university domain matrix and uses secure protocol schemes.
    """
    try:
        parsed = urlparse(url)
        if parsed.scheme != 'https':
            return False
        return parsed.netloc in ALLOWED_DOMAINS
    except Exception:
        return False

def safely_download_pdf(url):
    """
    SECURITY FIX 3: MEMORY EXHAUSTION DOS PROTECTOR
    Streams down data chunk by chunk and validates constraints prior to 
    allocating byte array pipelines inside system RAM.
    """
    if not is_safe_url(url):
        raise ValueError("SSRF Alert: Target domain is not permitted.")

    print(f"Downloading audited PDF stream from {url}...")
    response = requests.get(url, stream=True, timeout=10)
    response.raise_for_status()

    # Early check on headers if present
    content_length = response.headers.get('Content-Length')
    if content_length and int(content_length) > MAX_FILE_SIZE:
        raise ValueError("Target document payload exceeds maximum processing size limits.")

    downloaded_bytes = bytearray()
    for chunk in response.iter_content(chunk_size=8192):
        if chunk:
            downloaded_bytes.extend(chunk)
            if len(downloaded_bytes) > MAX_FILE_SIZE:
                raise ValueError("Payload boundary exceeded during operational download.")

    return io.BytesIO(downloaded_bytes)


def analyze_pdf_bloodbath(pdf_url):
    """
    Downloads the PDF in-memory securely and scans for Pass/Fail keywords
    to generate the 'Bloodbath Meter' statistics.
    """
    try:
        # Load PDF using our hardened streaming handler
        pdf_stream = safely_download_pdf(pdf_url)
        
        total_students = 0
        passed = 0
        failed = 0
        
        with pdfplumber.open(pdf_stream) as pdf:
            pages_to_scan = min(len(pdf.pages), 5) 
            
            for i in range(pages_to_scan):
                text = pdf.pages[i].extract_text()
                if not text:
                    continue
                
                passes = len(re.findall(r'\b(SUCCESSFUL|PASS|P)\b', text, re.IGNORECASE))
                fails = len(re.findall(r'\b(UNSUCCESSFUL|FAILS|ATKT|F)\b', text, re.IGNORECASE))
                
                passed += passes
                failed += fails
                
        total_students = passed + failed
        
        if total_students == 0:
            return {"status": "unknown", "pass_rate": 0, "message": "Could not parse data"}
            
        pass_rate = round((passed / total_students) * 100, 1)
        
        if pass_rate < 30:
            tier = "🔴 Bloodbath"
        elif pass_rate < 60:
            tier = "🟡 Tough Grading"
        else:
            tier = "🟢 High Pass Rate"
            
        return {
            "status": "success",
            "pass_rate": pass_rate,
            "tier": tier,
            "sample_size": total_students
        }
        
    except Exception as e:
        print(f"PDF Engine Error: {e}")
        return {"status": "error", "message": str(e)}

def extract_seat_result(pdf_url, seat_number):
    """
    Scans the entire PDF for a specific Seat Number and returns that exact row.
    """
    try:
        # Load PDF using our hardened streaming handler
        pdf_stream = safely_download_pdf(pdf_url)
        
        with pdfplumber.open(pdf_stream) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if not text:
                    continue
                
                lines = text.split('\n')
                for line in lines:
                    if str(seat_number) in line:
                        return {"status": "found", "data": line.strip()}
                        
        return {"status": "not_found", "message": "Seat number missing from gazette."}
    except Exception as e:
        return {"status": "error", "message": str(e)}