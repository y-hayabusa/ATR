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
#image_path = "../image/street2.jpg"
image_path = "../image/bag_image_2025-05-27_7482.jpg"

# 画像をbase64にエンコードする
base64_image = encode_image(image_path)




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
                {"type": "text", "text": ("各エリアにあるランドマークや文字、案内サイン、設備（階段・エスカレーター・エレベーター）を列挙して。"
                                          "それぞれについて：どこの座標内に写っているか（画像を九分割したもの 例：(1,0)～(2,2)）、何が写っているか、"
                                          "経路案内に使えそうかどうか、その設備や看板が上下どちらの階に向かっているか（可能なら）、大きく書かれた文字（認識された文字と意味）、"
                                          "認識の信頼度（1〜100）、カメラからの推定距離（おおよそでいい）を表や箇条書きで整理して回答して。"
                                          "出力形式は{写っているもの,座標範囲,経路案内に使えるか,上下どちらの階につながっているか,書かれている実際の文字列と文字認識の信頼度,"
                                          "認識の信頼度,推定距離}についての箇条書きにして。"
                                          "例は{洋服店,(0,1)~(0,2),経路案内に使える,どちらにもつながっていない,UNIQLO 文字の信頼度90,認識の信頼度95,約10m}。"
                                          "この例を真似して出力してください。また、階段・エスカレーター・エレベーターの有無は？最後に座標の(0,0)がどこかと、x,y軸の向きをおしえて。")},#                {"type": "text", "text": "この画像内のもので現実で絶対見落とさない物や文字について教えて。それぞれについて１から１００のあいだで認識の信頼度と、この画像を九分割（(0,0)〜(2,2)）で分割した際の座標を教えて。"},
 #               {"type": "text", "text": "Divide the image into a 3x3 grid using coordinates from (0,0) to (2,2), and for each grid section, identify any landmarks, text, signs, or facilities (stairs, elevators, escalators).For each detected item, please include:Grid location (e.g., (1,0)) What is shown Whether it is useful for navigation If it's a facility (stairs/escalator), whether it leads up or down (if possible) Any large text (recognized content and its meaning) Confidence level (1–100) for the recognition Estimated distance from the camera (roughly) Organize the answer as a table or bullet points."},  # ここに質問を書く
                {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image}"}}  # 画像の指定の仕方がちょい複雑
            ],
        },
   ],
)
print(res)
print(res.choices[0].message.content)


