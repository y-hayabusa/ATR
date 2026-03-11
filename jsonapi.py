#!/usr/bin/env python

#import openai
from openai import OpenAI
import base64
import json



#
#            cd ./catkin_ws/src/ros_class_yoshizawa/src
#



# 画像をbase64にエンコードする関数
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")




image_path="../image/bag_image_7.jpg"


# 画像をbase64にエンコードする
base64_image0 = encode_image(image_path)





client = OpenAI(
    # デフォルトでは環境変数 "OPENAI_API_KEY" を読み込みます
    api_key="REMOVED_API_KEY",
)


prompt = """
この画像に写っているものをJSON形式で出力してください。
形式は以下の例に従ってください。

例:
[
  {物体: "廊下上のスペース", 特徴: "商業施設やショッピングモールの一部と思われる通路。床は明るめの色で、奥に店舗が続いています"},
  {物体: "黒い壁と表示", 特徴: "右奥の壁は黒く、そこに白い縦書きの文字が表示されています。店舗の案内や看板の一部のようです"}
]
"""




response = client.chat.completions.create(
    model="gpt-4o",   # JSON形式出力なら gpt-4o-mini や gpt-4.1 が扱いやすい
    messages=[
        {"role": "system", "content": "あなたは画像解析を行い、指定された形式のJSONを出力するアシスタントです。"},
        #{"role": "system", "content": "こんにちは。"},
        {"role": "user", "content": prompt},
        {"role": "user", "content": "画像: ", "image_url": {"url": f"data:image/jpeg;base64,{base64_image0}"}}  # ここに画像のURLを入れる
    ],
    temperature=0
)

#print(res)
print(response.choices[0].message.content.strip())


# 出力をJSONとして整形
json_output = response.choices[0].message.content

# JSONとしてパースして表示
try:
    parsed = json.loads(json_output)
    print(json.dumps(parsed, ensure_ascii=False, indent=2))
except json.JSONDecodeError:
    print("JSON形式での出力に失敗しました:\n", json_output)
