import requests

from django.conf import settings


class IMGBBHelper:
    
    
    def post(image_file):
        response = requests.post(
            "https://api.imgbb.com/1/upload",
            params={"key": settings.IMGBB_API_KEY},
            files={"image": image_file}
        )
        print(response.json()["data"])
        data = {
           'url' : response.json()["data"]["image"]['url'],
           'delete_url' : response.json()["data"]['delete_url']
        }
        return data
    
    
    def delete(delete_url):
        response = requests.get(
            delete_url,)
        if response.status_code == 200:
            return True
        else:
            return False
        
    