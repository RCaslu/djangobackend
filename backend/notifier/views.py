from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json
import requests
from google.oauth2 import service_account
import google.auth.transport.requests
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # pasta do arquivo atual

SERVICE_ACCOUNT_FILE = os.path.join(BASE_DIR, 'firebase-service-account.json')

SCOPES = ['https://www.googleapis.com/auth/firebase.messaging']

def get_access_token():
    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES
    )
    request = google.auth.transport.requests.Request()
    credentials.refresh(request)
    return credentials.token

@csrf_exempt
def send_notification(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        token = data.get('token')
        title = data.get('title')
        body = data.get('body')

        access_token = get_access_token()

        url = 'https://fcm.googleapis.com/v1/projects/notificationapp-5d6ba/messages:send'

        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json; UTF-8',
        }

        payload = {
            "message": {
                "token": token,
                "notification": {
                    "title": title,
                    "body": body
                }
            }
        }

        fcm_response = requests.post(url, headers=headers, json=payload)
        return JsonResponse({
            "firebase_status": fcm_response.status_code,
            "firebase_response": fcm_response.json()
        })

    return JsonResponse({"error": "Método não permitido"}, status=405)
