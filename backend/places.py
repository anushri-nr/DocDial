import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY")

def fetch_google_places(lat, lon, search_radius):
	"""Fetch healthcare facilities using Google Places API"""
	if not GOOGLE_PLACES_API_KEY:
		raise ValueError("GOOGLE_PLACES_API_KEY not set in .env file")
	
	location = f"{lat},{lon}"
	
	# Search for hospitals first
	hospitals_url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
	hospitals_params = {
		"location": location,
		"radius": search_radius,
		"type": "hospital",
		"key": GOOGLE_PLACES_API_KEY
	}
	
	print(f"Fetching hospitals within {search_radius}m of ({lat}, {lon})...")
	hospitals_response = requests.get(hospitals_url, params=hospitals_params, timeout=10)
	hospitals_response.raise_for_status()
	hospitals_data = hospitals_response.json()
	
	# Search for doctors/medical clinics
	doctors_url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
	doctors_params = {
		"location": location,
		"radius": search_radius,
		"keyword": "clinic|doctor",
		"key": GOOGLE_PLACES_API_KEY
	}
	
	print(f"Fetching medical clinics within {search_radius}m...")
	doctors_response = requests.get(doctors_url, params=doctors_params, timeout=10)
	doctors_response.raise_for_status()
	doctors_data = doctors_response.json()
	
	return {
		"hospitals": hospitals_data,
		"clinics": doctors_data
	}



if __name__ == "__main__":
    lat, lon = 29.6172082, -82.3802747
    radius = 2000
    try:
        data = fetch_google_places(lat, lon, radius)
        hospitals = data["hospitals"].get("results", [])
        clinics = data["clinics"].get("results", [])
        
        print(f"\nFound {len(hospitals)} hospitals")
        print(f"Found {len(clinics)} medical clinics/doctors")
        
        print("\n--- Hospitals ---")
        for hospital in hospitals[:5]:  # Show first 5
            print(f"Name: {hospital.get('name')}")
            print(f"Address: {hospital.get('vicinity')}")
            print(f"Rating: {hospital.get('rating', 'N/A')}")
            print(f"Phone: {hospital.get('international_phone_number', 'N/A')}")
            print()
        
        print("\n--- Clinics/Doctors ---")
        for clinic in clinics[:5]:  # Show first 5
            print(f"Name: {clinic.get('name')}")
            print(f"Address: {clinic.get('vicinity')}")
            print(f"Rating: {clinic.get('rating', 'N/A')}")
            print(f"Phone: {clinic.get('international_phone_number', 'N/A')}")
            print()
            
    except requests.exceptions.RequestException as exc:
        print(f"Request failed: {exc}")
    except ValueError as exc:
        print(f"Configuration error: {exc}")