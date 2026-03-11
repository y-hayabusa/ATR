#!/usr/bin/env python

import rosbag
import rospy
import numpy as np
import matplotlib.pyplot as plt
from cv_bridge import CvBridge
import sys
import os
import cv2
import collections
from skimage.morphology import medial_axis
import networkx as nx
import copy
import openai
import base64

#
#        cd ./catkin_ws/src/ros_class_yoshizawa/src
#








#初期化
image_path12= 0
image_path11= 0
image_path10= 0
image_path9= 0
image_path8= 0
image_path7= 0
image_path6= 0
image_path5= 0
image_path4= 0
image_path3= 0
image_path2= 0
image_path1= 0
image_path0= 0




# 画像をbase64にエンコードする関数
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")






image_path0= "../image/bag_image_2025-05-27_6871.jpg"


#street6    3　　　　　　　　　　　　　　　　　　　　　　　　　　　　　　分かれ道あり    1
#street5    2(一回だけ1になった)                                 なし               0
#street7    2                                                 なし                    0
#bag_image_2025-05-27_7316   3,2　　　　　　　　　　　　　　　　　　　　一回あり　あとはなし　　　　　1　　　　けすと０　柱で１
#bag_image_2025-05-27_6871    2(一回だけ1になった)　　　　　　　　　　　　　なし　　　　　　　　　　　　　0,1　エスカレータ消すと0
#bag_image_2025-05-27_6515    2(一回だけ1になった)　　　　　　　　　　　　　　　なし
#bag_image_2025-05-27_6293     2(一回だけ1になった)　　　　　　　　　　　　　　　　なし
#bag_image_2025-05-29-2_0     認識できなかった　くらいらしい　　　　　なし
#bag_image_2025-05-29-2_32     明るくしても認識できず　理由を述べなくていいようにしたら認識できた１，２ 明るくなくても大丈夫そう　　　　　　　　　　　　　　　分かれ道はない
#bag_image_2025-05-29-2_38         3,2                                                     あり




#直線なら2っぽい　分かれ道があるなら3以上かな





# 画像をbase64にエンコードする
if image_path0!=0:
    base64_image0 = encode_image(image_path0)
if image_path1!=0:
    base64_image1 = encode_image(image_path1)
if image_path2!=0:
    base64_image2 = encode_image(image_path2)
if image_path3!=0:
    base64_image3 = encode_image(image_path3)
if image_path4!=0:
    base64_image4 = encode_image(image_path4)
if image_path5!=0:    
    base64_image5 = encode_image(image_path5)
if image_path6!=0:    
    base64_image6 = encode_image(image_path6)
if image_path7!=0:    
    base64_image7 = encode_image(image_path7)
if image_path8!=0:    
    base64_image8 = encode_image(image_path8)
if image_path9!=0:    
    base64_image9 = encode_image(image_path9)
if image_path10!=0:    
    base64_image10 = encode_image(image_path10)
if image_path11!=0:    
    base64_image11 = encode_image(image_path11)
if image_path12!=0:    
    base64_image12 = encode_image(image_path12)





for i in range(5):  # 3回繰り返し
    print(f"\n--- 認識 {i+1} 回目 ---")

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
                    {"type": "text", "text": (                    
                        "画像内にある通行可能な通路の数はいくつありますか。数字だけで答えてください。"

                        )},
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image0}"}},                   
                ],
            },
    ],
    temperature=0.0
    )
    #print(res)
    print(res.choices[0].message.content)


for i in range(5):  # 3回繰り返し
    print(f"\n--- 認識 {i+1} 回目 ---")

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
                    {"type": "text", "text": (                    
                        "画像内に分かれ道はありますか？"

                        )},
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image0}"}},                   
                ],
            },
    ],
    temperature=0.0
    )
    #print(res)
    print(res.choices[0].message.content)


for i in range(5):  # 3回繰り返し
    print(f"\n--- 認識 {i+1} 回目 ---")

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
                    {"type": "text", "text": (                    
                        "画像内にエスカレーターや階段を柱とした場合分かれ道はありますか？ある場合は１をない場合は０のみを出力してください"

                        )},
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image0}"}},                   
                ],
            },
    ],
    temperature=0.0
    )
    #print(res)
    print(res.choices[0].message.content)



