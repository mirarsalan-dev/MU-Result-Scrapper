import re
import requests
from bs4 import BeautifulSoup

def clean_text(text):
    """Remove extra spaces, tabs, and newlines."""
    return " ".join(text.split()) if text else ""

def infer_faculty(title):
    """Infer the faculty based on keywords found in the exam title."""
    t = title.upper()
    if any(k in t for k in ["B.E", "ENGINEERING", "MCA", "B.TECH", "M.E", "ARCHITECTURE"]):
        return "Technology"
    if any(k in t for k in ["B.SC", "M.SC", "COMPUTER SCIENCE", "INFORMATION TECHNOLOGY", "I.T."]):
        return "Science"
    if any(k in t for k in ["B.COM", "M.COM", "BMS", "BAF", "BBI", "COMMERCE", "MANAGEMENT"]):
        return "Commerce"
    if any(k in t for k in ["B.A", "M.A", "ARTS", "HUMANITIES", "LL.B", "LAW", "B.ED"]):
        return "Arts"
    return "Arts"  # Catch-all default

def parse_semester(title):
    """Extract semester (Roman, numeric, or words) using regex."""
    t = title.upper()
    # Match patterns like SEM-V, SEMESTER VI, SEM III, SEMESTER 3, SEM. I
    match = re.search(r'SEM(?:ESTER)?[\.\s-]*([IVXLCDM\d]+)', t)
    if match:
        return f"Sem {match.group(1)}"
    return "N/A"

def parse_exam_type(title):
    """Categorize exam into Regular, Revaluation, or KT/Repeater."""
    t = title.upper()
    if "REVALUATION" in t:
        return "Revaluation"
    if any(k in t for k in ["REPEATER", "KT", "ALLOWED TO KEEP TERMS"]):
        return "KT/Repeater"
    return "Regular"

def fetch_mu_results():
    """Scrapes and parses results from mumresults.in with error handling."""
    url = "https://www.mumresults.in/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    results = []
    
    try:
        # 5-second timeout to prevent stalling the app
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'lxml')
        
        # Target anchors or table links containing results
        links = soup.find_all('a', href=True)
        
        for idx, link in enumerate(links):
            href = link['href']
            # Target relative or specific target links from MU results site
            if "javascript" in href.lower() or not href.strip():
                continue
                
            # Normalize absolute URL
            full_url = href if href.startswith('http') else f"https://www.mumresults.in/{href.lstrip('/')}"
            raw_title = clean_text(link.get_text())
            
            # Filter out generic structural links (like Home, Contact Us, etc.)
            if len(raw_title) < 10 or any(k in raw_title.upper() for k in ["HOME", "CONTACT", "BACK", "MUMBAI UNIVERSITY"]):
                continue
                
            faculty = infer_faculty(raw_title)
            semester = parse_semester(raw_title)
            exam_type = parse_exam_type(raw_title)
            
            results.append({
                "id": idx,
                "title": raw_title,
                "url": full_url,
                "faculty": faculty,
                "semester": semester,
                "type": exam_type
            })
            
    except Exception as e:
        print(f"Scraping error: {e}. Injecting high-fidelity mock data fallback.")
        # Fallback Mock Data for stable development/offline testing
        mock_data = [
            {"id": 1, "title": "B.Sc. (INFORMATION TECHNOLOGY) (SEM-V) (CHOICE BASED) (REVALUATION)", "url": "#", "faculty": "Science", "semester": "Sem V", "type": "Revaluation"},
            {"id": 2, "title": "B.E. (COMPUTER ENGINEERING) (SEM-VII) (CBCGS) (REGULAR)", "url": "#", "faculty": "Technology", "semester": "Sem VII", "type": "Regular"},
            {"id": 3, "title": "B.COM (BANKING AND INSURANCE) (SEM-VI) (REPEATER)", "url": "#", "faculty": "Commerce", "semester": "Sem VI", "type": "KT/Repeater"},
            {"id": 4, "title": "M.A. (HUMANITIES) (SEM-II) (CHOICE BASED)", "url": "#", "faculty": "Arts", "semester": "Sem II", "type": "Regular"},
            {"id": 5, "title": "MASTER OF COMPUTER APPLICATIONS (MCA) (SEM-III) (REGULAR)", "url": "#", "faculty": "Technology", "semester": "Sem III", "type": "Regular"},
            {"id": 6, "title": "B.Sc. (COMPUTER SCIENCE) (SEM-VI) (REVALUATION)", "url": "#", "faculty": "Science", "semester": "Sem VI", "type": "Revaluation"}
        ]
        return mock_data

    return results