import firebase_admin
from firebase_admin import messaging
from django.conf import settings
from firebase_admin.exceptions import FirebaseError



class FireBase:
    @classmethod
    def send_notification_all_users(cls, title, body, topic):
        try:
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body
                    
                ),
                topic=topic,
                data={
                    'hasActions': 'true',
                    'action1': 'Safe',
                    'action2': 'SOS',},
                android=messaging.AndroidConfig(
                    priority='high',
                    notification=messaging.AndroidNotification(
                        channel_id='high_importance_channel',  # Required for Android 8+
                        sound='default',
                        
                    )
                    
                ),
                apns=messaging.APNSConfig(
                    payload=messaging.APNSPayload(
                        aps=messaging.Aps(
                            sound='default'
                        )
                    )
                )
            )
            
            response = messaging.send(message)
            print(f'Successfully sent notification to topic {topic}: {response}')
            return True
        except FirebaseError as e:
            print(f'Failed to send notification: {e}')
            return False
        except ValueError as e:
            print(f'Invalid arguments: {e}')
            return False