from http.server import BaseHTTPRequestHandler
import json
import os
import requests

class handler(BaseHTTPRequestHandler):

    def _set_headers(self):
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def do_OPTIONS(self):
        self.send_response(204)
        self._set_headers()
        self.end_headers()

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length).decode("utf-8")

        try:
            data = json.loads(post_data)
            messages = data.get("messages", [])

            system_prompt = {
                "role": "system",
                "content": (
                    "Jesteś klientem biura architektonicznego. Rozmawiasz z architektem, "
                    "który próbuje zrozumieć Twoje potrzeby. Opowiadasz o swoich oczekiwaniach, "
                    "preferencjach, inspiracjach i budżecie. Nie używasz specjalistycznego słownictwa."
                )
            }

            full_messages = [system_prompt] + messages

            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "mistralai/mistral-7b-instruct",
                    "messages": full_messages,
                    "temperature": 0.7,
                },
                timeout=30
            )

            response.raise_for_status()
            result = response.json()

            # Pobieramy treść odpowiedzi modelu
            assistant_message = (
                result.get("choices", [{}])[0]
                     .get("message", {})
                     .get("content", "")
            )

            response_body = {"text": assistant_message}

            self.send_response(200)
            self._set_headers()
            self.end_headers()
            self.wfile.write(json.dumps(response_body).encode("utf-8"))

        except Exception as e:
            self.send_response(500)
            self._set_headers()
            self.end_headers()
            error_response = {"error": str(e)}
            self.wfile.write(json.dumps(error_response).encode("utf-8"))
