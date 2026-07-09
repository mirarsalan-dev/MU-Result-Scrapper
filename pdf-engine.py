import pdfplumber
import requests
import io
import re

def analyze_pdf_bloodbath(pdf_url):
    """
    Downloads the PDF in-memory and scans for Pass/Fail keywords
    to generate the 'Bloodbath Meter' statistics [1.1.1, 1.2.2].
    """
    try:
        print(f"Downloading PDF stream from {pdf_url}...")
        response = requests.get(pdf_url, stream=True, timeout=10)
        response.raise_for_status()
        
        # Load PDF into memory stream [1.1.2]
        pdf_stream = io.BytesIO(response.content)
        
        total_students = 0
        passed = 0
        failed = 0
        
        # Open with pdfplumber [1.1.1]
        with pdfplumber.open(pdf_stream) as pdf:
            # To save time, we only sample the first 5 pages for the ratio
            pages_to_scan = min(len(pdf.pages), 5) 
            
            for i in range(pages_to_scan):
                text = pdf.pages[i].extract_text()
                if not text:
                    continue
                
                # Regex looking for standard MU result markers
                # (You may need to tweak these words based on the specific gazette format)
                passes = len(re.findall(r'\b(SUCCESSFUL|PASS|P)\b', text, re.IGNORECASE))
                fails = len(re.findall(r'\b(UNSUCCESSFUL|FAILS|ATKT|F)\b', text, re.IGNORECASE))
                
                passed += passes
                failed += fails
                
        total_students = passed + failed
        
        if total_students == 0:
            return {"status": "unknown", "pass_rate": 0, "message": "Could not parse data"}
            
        pass_rate = round((passed / total_students) * 100, 1)
        
        # The Bloodbath Logic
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
    Scans the entire PDF for a specific Seat Number and returns that exact row [1.1.1, 1.1.3].
    """
    try:
        response = requests.get(pdf_url, stream=True)
        pdf_stream = io.BytesIO(response.content)
        
        with pdfplumber.open(pdf_stream) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if not text:
                    continue
                
                # Split text into rows and search for the seat number
                lines = text.split('\n')
                for line in lines:
                    if str(seat_number) in line:
                        return {"status": "found", "data": line.strip()}
                        
        return {"status": "not_found", "message": "Seat number missing from gazette."}
    except Exception as e:
        return {"status": "error", "message": str(e)}