# import firebase_admin
# from firebase_admin import messaging
# from django.conf import settings

# firebase_admin.initialize_app(settings.CRED)

# class FireBase:
#     @classmethod
#     def send_notification_all_users(cls, title, body, topic):
#         message = messaging.Message(
#             notification=messaging.Notification(
#                 title=title,
#                 body=body
#             ),
#             topic=topic,
#             android=messaging.AndroidConfig(
#                 priority='high'
#             )
#         )
#         response = messaging.send(message)
#         print(f'Notification sent: {response}')
