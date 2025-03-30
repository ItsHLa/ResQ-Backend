# from io import BytesIO
# from PIL import Image

# class GridFSConnection:
    

#     @classmethod
#     def set_photo(cls, fs, photo, file_name):
#         if hasattr(photo, "read"):
#             photo = BytesIO(photo.read())
#         file_id = fs.put(photo, file_name = file_name)
#         return file_id
    
#     @classmethod
#     def get_photo(cls, fs, photo):
#         photo = fs.get(photo)
#         return photo
    
#     @classmethod
#     def get_default_photo(cls, fs):
#         photo = fs.find_one({"filename": "default_profile.jpg"})
#         return photo