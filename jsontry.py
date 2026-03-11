#!/usr/bin/env python

import openai
import base64
import json



#
#            cd ./catkin_ws/src/ros_class_yoshizawa/src
#






# 画像をbase64にエンコードする関数
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")



image_path0= "../image/bag_image_7.jpg"
#通路　右に回転ドア　左に案内板　ひといる


base64_image0 = encode_image(image_path0)






prompt = """
この画像に写っているものをJSON形式で出力してください。
形式は以下の例に従ってください。

例:
[
  {物体: "廊下上のスペース", 特徴: "商業施設やショッピングモールの一部と思われる通路。床は明るめの色で、奥に店舗が続いています"},
  {物体: "黒い壁と表示", 特徴: "右奥の壁は黒く、そこに白い縦書きの文字が表示されています。店舗の案内や看板の一部のようです"}
]
"""


res = openai.chat.completions.create(
model="gpt-4o",
messages=[
    {
        "role": "system",
        "content":  "あなたは画像解析を行い、指定された形式のJSONを出力するアシスタントです。"
#           "content": "please use Japanese."
    },
        {
            "role": "user",
            "content": [                
                {"type": "text", "text": prompt },
                {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image0}"}}                   
            ],
        },
],
temperature=0.0
)
#print(res)
#print(res.choices[0].message.content)


#print(type( res.choices[0].message.content))



outputlist=res.choices[0].message.content.splitlines()

# 出力をJSONとして整形
json_output =  "\n".join(outputlist[1:len(outputlist)-1])

#print(json_output)

# JSONとしてパースして表示
try:
    parsed = json.loads(json_output)
    print(json.dumps(parsed, ensure_ascii=False, indent=2))
except json.JSONDecodeError as e:
    print(f"エラーメッセージ: {e.msg}")
    print(f"エラー位置: {e.pos}")
    print(f"エラー行番号: {e.lineno}")
    print(f"エラー列番号: {e.colno}")



