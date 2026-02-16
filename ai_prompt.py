
import websocket
import asyncio
import websockets
import uuid
import json
import urllib.request
import urllib.parse
import time
import rel


from datetime import datetime


# server_address = "127.0.0.1:8188"
#client_id = str(uuid.uuid4())

# ws  = websocket.WebSocket









def queue_prompt(prompt, client_id_ws):
    server_address = "127.0.0.1:8188"
    p = {"prompt": prompt, "client_id": client_id_ws}
    data = json.dumps(p).encode('utf-8')
    req =  urllib.request.Request("http://{}/prompt".format(server_address), data=data)

    while True:
        out = ws.recv()
        print('recv:', out)
        if isinstance(out, str):
            message = json.loads(out)
            print('message:',message)
            if message['type'] == 'executing':
                data = message['data']
                print(data)
#                 if data['node'] is None and data['prompt_id'] == prompt_id:
#                     break #Execution is done
#         else:
#             continue #previews are binary data
#     print("comfyui is process over!!!, prompt_id:{}".format(prompt_id))
#     return json.loads(urllib.request.urlopen(req).read())



def on_open(ws):
    print('on_open')

def on_message(ws):
    print('on_message')


if __name__ == "__main__":
    
    #websocket_uri = "ws://127.0.0.1:8188" 
    #asyncio.run(connect_and_communicate(websocket_uri))

    client_recv_timeout = 10
    client_id_ws = str(uuid.uuid4())
    server_address = "127.0.0.1:8188"

    ws = websocket.WebSocket("wss://api.gemini.com/v1/marketdata/BTCUSD",on_open=on_open,on_message=on_message)
    ws.connect("ws://{}/ws?clientId={}".format(server_address, client_id_ws))
    ws.settimeout(client_recv_timeout)

    prompt = '{\'title\':\'hello world\'}'
    queue_prompt(prompt_text3, client_id_ws)
   



prompt_text3 = """
{
  "1": {
    "inputs": {
      "model": "wd-v1-4-vit-tagger-v2",
      "threshold": 0.35000000000000003,
      "character_threshold": 0.85,
      "replace_underscore": false,
      "trailing_comma": false,
      "exclude_tags": "",
      "tags": "1girl, solo, long_hair, brown_hair, shirt, long_sleeves, outdoors, pants, plant, denim, ground_vehicle, motor_vehicle, jeans, realistic",
      "image": [
        "5",
        0
      ]
    },
    "class_type": "WD14Tagger|pysssss",
    "_meta": {
      "title": "WD14 Tagger 🐍"
    }
  },
  "5": {
    "inputs": {
      "url": "https://cdn-4.vshotsapp.com/compress_video_v6/cp_15906752_75611df1ceff4467b57454e9a179d3ab.mp4?ci-process=snapshot&time=19&width=500&format=jpg"
    },
    "class_type": "EZLoadImgFromUrlNode",
    "_meta": {
      "title": "Load Img From URL (EZ)"
    }
  }
}
"""