#!/usr/bin/env python

import openai
import base64



#
#cd ./catkin_ws/src/ros_class_yoshizawa/src
#





# 画像をbase64にエンコードする関数
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


con="画像には、商業施設のような場所が写っており、焼肉店の看板やポスターが見えます。右側には自動ドアがあり、外に通じているようです。床はタイル張りで、天井には照明が設置されています。"


prompt= "以下鍵括弧内は、ある画像について説明したものです。ここから、道案内で使用するランドマークを抽出してください。ランドマークは、目立ち、重複する可能性が少ないものを選択してください。「"+con+"」"




res = openai.chat.completions.create(
   model="gpt-4o",
   messages=[
       {
           "role": "system",
           "content": "日本語で返答してください。"
#           "content": "please use Japanese."
       },
        {
            "role": "user",
            "content": [
  #              {"type": "text", "text": "この画像で経路案内に使えそうなランドマークについて説明した上で、この階にある階段かエレベーター、エスカレータが写ってるかも教えて。さらに階段とエスカレーターの場合は今の階から上の階につながっているか下の階へつながっているか説明して。大きく書かれた文字があればそれも教えて。ランドマークや階段などの説明の際に画面を九分割した座標(0,0)から(3,3)の間でその位置を教えて。それぞれの説明と文字認識の信頼度を1から100の間で説明して。それぞれへの距離も説明して"},  # ここに質問を書く
                {"type": "text", "text": (  prompt)}
            ],
        },
   ],
)
print(res)
print(res.choices[0].message.content)


