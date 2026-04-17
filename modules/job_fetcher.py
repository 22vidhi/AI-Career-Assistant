import streamlit as st

load_dotenv()
RAPIDAPI_KEY = os.getenv("RAPID_JOB_API_KEY")

# Fallback to Streamlit secrets for Cloud deployment
if not RAPIDAPI_KEY and "RAPID_JOB_API_KEY" in st.secrets:
    RAPIDAPI_KEY = st.secrets["RAPID_JOB_API_KEY"]

URL = "https://jsearch.p.rapidapi.com/search"
HEADERS = {
    "X-RapidAPI-Key": RAPIDAPI_KEY,
    "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
}

def fetch_jobs(query, location="remote"):
    """
    Search for jobs on JSearch API (RapidAPI)
    Query should look like "Python Developer in London" or just "Python Developer"
    """
    load_dotenv()
    RAPIDAPI_KEY = os.getenv("RAPID_JOB_API_KEY")
    
    # Fallback to Streamlit secrets for Cloud deployment
    if not RAPIDAPI_KEY and "RAPID_JOB_API_KEY" in st.secrets:
        RAPIDAPI_KEY = st.secrets["RAPID_JOB_API_KEY"]
    
    if not RAPIDAPI_KEY:
        print("Error: RAPID_JOB_API_KEY is not set in your .env file.")
        return []
    
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }
    
    querystring = {
        "query": f"{query} in {location}",
        "page": "1",
        "num_pages": "1"
    }
    
    try:
        response = requests.get(URL, headers=headers, params=querystring)
        response.raise_for_status()
        data = response.json()
        return data.get("data", [])
    except Exception as e:
        print(f"Error fetching jobs: {e}")
        return []
