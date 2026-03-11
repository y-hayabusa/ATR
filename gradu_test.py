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


# 画像のパス
#セットだとうまくいかない
image_path = "../image/bag_image_2025-05-27_5216.jpg"

#移動がうまくいかない
image_path = "../image/bag_image_2025-05-27_4139.jpg"

#アクションうまくいく
image_path = "../image/bag_image_2025-05-27_7301.jpg"

#アクションうまくいkanai
image_path = "../image/bag_image_2025-05-27_2224.jpg"

#アクション焼肉
image_path = "../image/bag_image_2025-05-27_5255.jpg"


# 画像をbase64にエンコードする
base64_image = encode_image(image_path)

#セットだとうまくいかない
prompt=                    """この画像について説明してください。
        画像内に分かれ道はありますか。
        画像を撮った位置は通路ですか。広場ですか。
        それとも、行き止まり，エスカレータ，扉など，直進移動が不可能または制限される地点ですか。"""

#移動がうまくいかない
prompt="""あなたはロボットの遠隔操作AIです。ロボットの前方を撮ったカメラの画像をもとに、ロボットを通路に沿って移動させてください。ロボットが実行できるコマンドは「直進」、
「左に緩やかに向きを変える」、「右に緩やかに向きを変える」、「行き止まりや曲がり角で左に向きを変える」、「行き止まりや曲がり角で左に向きを変える」の5つで、
ロボットはそれぞれのコマンドに従って1m程度進みます。今回の画像に対してどのようなコマンドを出しますか？"""

#あくしょん
prompt="""        画像内に分かれ道はありますか。
        画像を撮った位置は通路ですか。広場ですか。
        それとも、行き止まり，エスカレータ，扉など，直進移動が不可能または制限される地点ですか。"""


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
                {"type": "text", "text": (  prompt
        )},#                {"type": "text", "text": "この画像内のもので現実で絶対見落とさない物や文字について教えて。それぞれについて１から１００のあいだで認識の信頼度と、この画像を九分割（(0,0)〜(2,2)）で分割した際の座標を教えて。"},
 #               {"type": "text", "text": "Divide the image into a 3x3 grid using coordinates from (0,0) to (2,2), and for each grid section, identify any landmarks, text, signs, or facilities (stairs, elevators, escalators).For each detected item, please include:Grid location (e.g., (1,0)) What is shown Whether it is useful for navigation If it's a facility (stairs/escalator), whether it leads up or down (if possible) Any large text (recognized content and its meaning) Confidence level (1–100) for the recognition Estimated distance from the camera (roughly) Organize the answer as a table or bullet points."},  # ここに質問を書く
                {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image}"}}  # 画像の指定の仕方がちょい複雑
            ],
        },
   ],
)
print(res)
print(res.choices[0].message.content)


