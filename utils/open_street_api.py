import requests
from time import sleep
from typing import Optional, Dict

class NominatimReverse:
    """
    كلاس يحتوي على static methods للوصول إلى Nominatim Reverse Geocoding API
    """
    
    BASE_URL = "https://nominatim.openstreetmap.org/reverse"
    DEFAULT_HEADERS = {"User-Agent": "NominatimReverse/1.0"}
    
    @staticmethod
    def set_user_agent(user_agent: str):
        """تعيين User Agent مخصص"""
        NominatimReverse.DEFAULT_HEADERS["User-Agent"] = user_agent
    
    @staticmethod
    def get_response(
        lat: float,
        lon: float,
        language: str = "ar",
        timeout: int = 10
    ) -> Optional[Dict]:
        """
        يحصل على الـ response الخام من Nominatim API
        
        :param lat: خط العرض
        :param lon: خط الطول
        :param language: لغة النتائج (ar, en, etc.)
        :param timeout: مهلة الاتصال بالثواني
        :return: الـ response كـ dictionary أو None إذا فشل
        """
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
            sleep(1)  # احترام rate limit
            return response.json()
        except Exception:
            return None

    @staticmethod
    def get_address(
        lat: float,
        lon: float,
        language: str = "ar"
    ) -> Optional[str]:
        """
        يحصل على عنوان نصي من الإحداثيات
        
        :param lat: خط العرض
        :param lon: خط الطول
        :param language: لغة النتائج
        :return: نص العنوان أو None إذا فشل
        """
        response = NominatimReverse.get_response(lat, lon, language)
        return response.get("display_name") if response else None

# طريقة الاستخدام
if __name__ == "__main__":
    # تعيين User Agent مخصص (اختياري)
    NominatimReverse.set_user_agent("MyApp/1.0")
    
    # استدعاء مباشر من اسم الكلاس
    response = NominatimReverse.get_response(33.5138, 36.2765)
    
    if response:
        print("النتيجة الكاملة:")
        print(response)
        
        print("\nالعنوان النصي:")
        print(NominatimReverse.get_address(33.5138, 36.2765))
    else:
        print("فشل في الحصول على البيانات")