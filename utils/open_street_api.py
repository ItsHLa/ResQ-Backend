import requests
from time import sleep
from typing import Optional, Dict

class NominatimReverse:
   
    
    BASE_URL = "https://nominatim.openstreetmap.org/reverse"
    DEFAULT_HEADERS = {"User-Agent": "MyGeocoder/1.0"}
    
    @staticmethod
    def set_user_agent(user_agent: str):
       
        NominatimReverse.DEFAULT_HEADERS["User-Agent"] = user_agent
    
    @staticmethod
    def get_response(
        lat: float,
        lon: float,
        language: str = "en",
        timeout: int = 10
    ) -> Optional[Dict]:
       
        params = {
            "lat": lat,
            "lon": lon,
            "format": "json",
            "accept-language": language
        }
        
        try:
            response = requests.get(
                NominatimReverse.BASE_URL,
                params=params,
                headers=NominatimReverse.DEFAULT_HEADERS,
                timeout=timeout
            )
            response.raise_for_status()
            sleep(1)  
            return response.json()
        except Exception:
            return None

    @staticmethod
    def get_address(
        lat: float,
        lon: float,
        language: str = "en"
    ) -> Optional[str]:
       
        response = NominatimReverse.get_response(lat, lon, language)
        return response.get("display_name") if response else None