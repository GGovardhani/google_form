from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import os
import pickle
from questions import questions

SCOPES = [
    "https://www.googleapis.com/auth/forms.body",
    "https://www.googleapis.com/auth/drive"
]

def authenticate():
    creds = None
    # Load saved credentials if they exist
    if os.path.exists("token.pkl"):
        with open("token.pkl", "rb") as token_file:
            creds = pickle.load(token_file)
    
    # If no valid creds, log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())  # automatically refresh expired token
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "client_secret.json", SCOPES
            )
            creds = flow.run_local_server(port=8080)  # fixed port avoids browser errors
        # Save credentials for next time
        with open("token.pkl", "wb") as token_file:
            pickle.dump(creds, token_file)
    
    return creds

def create_form(service):
    form = {
        "info": {
            "title": "ALC CLASSES QUIZ",
            "documentTitle": "Quiz Form"
        }
    }
    result = service.forms().create(body=form).execute()
    return result["formId"]

def add_questions(service, form_id):
    requests = []
    current_index = 0

    for q in questions:
        if q["type"] == "TEXT":
            requests.append({
                "createItem": {
                    "item": {
                        "title": q["title"],
                        "questionItem": {
                            "question": {
                                "required": True,
                                "textQuestion": {}
                            }
                        }
                    },
                    "location": {"index": current_index}
                }
            })

        elif q["type"] == "MCQ":
            requests.append({
                "createItem": {
                    "item": {
                        "title": q["title"],
                        "questionItem": {
                            "question": {
                                "required": True,
                                "choiceQuestion": {
                                    "type": "RADIO",
                                    "options": [{"value": opt} for opt in q["options"]],
                                    "shuffle": False
                                }
                            }
                        }
                    },
                    "location": {"index": current_index}
                }
            })

        current_index += 1

    service.forms().batchUpdate(formId=form_id, body={"requests": requests}).execute()

def main():
    creds = authenticate()
    service = build("forms", "v1", credentials=creds)

    form_id = create_form(service)
    add_questions(service, form_id)

    print("✅ Form created successfully!")
    print("🔗 Form link:")
    print(f"https://docs.google.com/forms/d/{form_id}/viewform")

if __name__ == "__main__":
    main()
