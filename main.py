import time
import json
import requests
import threading
from websocket import create_connection
from flask import Flask

# --- سيرفر وهمي لإرضاء Render ومنع توقف الكود ---
app = Flask('')

@app.route('/')
def home():
    return "السكربت شغال في الخلفية بنجاح!"

def run_web_server():
    # Render بيحدد البورت تلقائياً في البيئة بتاعته
    app.run(host='0.0.0.0', port=8080)

# --- بيانات الديسكورد الشخصية ---
TOKEN = "MTQ0OTg0Mzg1NjQ4ODI2ODA1MQ.G5eUZ7.ndU6lNvqZxSsDMq49NRM6Pzuv2jX7P1_0zPVGM"
TARGET_CHANNEL_ID = "1512395679958302843"
EMOJI = "👍"

def send_heartbeat(ws, interval):
    while True:
        time.sleep(interval / 1000)
        try:
            ws.send(json.dumps({"op": 1, "d": None}))
        except:
            break

def listen_and_react():
    while True:
        try:
            print("🔄 جاري الاتصال بالديسكورد...")
            ws = create_connection("wss://gateway.discord.gg/?v=9&encoding=json")
            
            hello_res = json.loads(ws.recv())
            heartbeat_interval = hello_res["d"]["heartbeat_interval"]
            
            threading.Thread(target=send_heartbeat, args=(ws, heartbeat_interval), daemon=True).start()

            auth_payload = {
                "op": 2,
                "d": {
                    "token": TOKEN,
                    "properties": {"$os": "windows", "$browser": "chrome", "$device": "pc"}
                }
            }
            ws.send(json.dumps(auth_payload))
            print("✅ تم الاتصال بنجاح ومراقبة الرسائل تعمل!")

            while True:
                result = ws.recv()
                if not result: break
                
                event = json.loads(result)
                if event.get("t") == "MESSAGE_CREATE":
                    msg_data = event["d"]
                    if msg_data.get("channel_id") == TARGET_CHANNEL_ID:
                        msg_id = msg_data.get("id")
                        author = msg_data.get("author", {}).get("username", "Unknown")
                        
                        url = f"https://discord.com/api/v9/channels/{TARGET_CHANNEL_ID}/messages/{msg_id}/reactions/{EMOJI}/@me"
                        response = requests.put(url, headers={"Authorization": TOKEN})
                        if response.status_code == 204:
                            print(f"🔥 تم التفاعل تلقائياً مع رسالة {author}")
                            
        except Exception as e:
            print(f"⚠️ انقطع الاتصال ({e})، إعادة محاولة بعد 5 ثوانٍ...")
            time.sleep(5)

if __name__ == "__main__":
    # تشغيل السيرفر الوهمي في تفرع جانبي
    threading.Thread(target=run_web_server, daemon=True).start()
    # تشغيل سكربت الديسكورد الأساسي
    listen_and_react()

