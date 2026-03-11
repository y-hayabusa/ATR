#!/usr/bin/env python

import rosbag
import rospy
import numpy as np
import matplotlib.pyplot as plt
from cv_bridge import CvBridge
import sys
import os
import cv2
import tf
import openai
import base64
import json
import math
import networkx as nx


import time
import logging



#5598がない


# ログの設定
logging.basicConfig(level=logging.INFO)
def call_openai_api_inter(image):
    try:
        # GPT APIを呼び出し


#        prompt = """
#        この画像に写っているものをJSON形式で出力してください。
#        さらに、画像内に分かれ道はありますか。ある場合は1をない場合は0を出力してください。
#        形式は以下の例に従ってください。

#        例:
#        "内容":[
#        {"物体": "廊下上のスペース", "特徴": "商業施設やショッピングモールの一部と思われる通路。床は明るめの色で、奥に店舗が続いています"},
#        {"物体": "黒い壁と表示", "特徴": "右奥の壁は黒く、そこに白い縦書きの文字が表示されています。店舗の案内や看板の一部のようです"}
#        ],
#        "分かれ道":"0"
#        """

        prompt = """
You are a visual scene analysis AI.
Please carefully look at the provided image.

Identify all visually distinct corridors or passageways that appear in the image.  
For each corridor, estimate:
1. The approximate normalized coordinates (u, v) of its entrance center on the image  
   - The top-left corner is (0,0), the bottom-right corner is (1,1)
2. The horizontal direction of that corridor relative to the image center:
   - "left" if it extends mainly to the left
   - "right" if it extends mainly to the right
   - "straight" if it extends roughly forward

Output only in pure JSON format like this:
```json
[
  { "xy": [0.32, 0.75], "direction": "straight" },
  { "xy": [0.12, 0.8], "direction": "left" }
]

        """


        res = openai.chat.completions.create(
        model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたはロボットのナビゲーション解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image}"}}
    ]}
],
        temperature=0.0
        )



        content = res.choices[0].message.content
        json_start = content.find('{')
        json_end = content.rfind('}') + 1
        json_output = content[json_start:json_end]


        try:
            parsed = json.loads(json_output)
            #print(json.dumps(parsed, ensure_ascii=False, indent=2))
            print(parsed)
            return parsed
        except json.JSONDecodeError as e:
            print(json_output)
            print("err")
            return call_openai_api_inter(image)
    
    except openai.RateLimitError as e:
        logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api_inter(image)  # 再試行
    except openai.OpenAIError as e:
        logging.error(f"An error occurred: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api_inter(image)  # 再試行
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api_inter(image)  # 再試行


    

def call_openai_api_path(image):
    try:
        # GPT APIを呼び出し


#        prompt = """
#        この画像に写っているものをJSON形式で出力してください。
#        さらに、画像内に分かれ道はありますか。ある場合は1をない場合は0を出力してください。
#        形式は以下の例に従ってください。

#        例:
#        "内容":[
#        {"物体": "廊下上のスペース", "特徴": "商業施設やショッピングモールの一部と思われる通路。床は明るめの色で、奥に店舗が続いています"},
#        {"物体": "黒い壁と表示", "特徴": "右奥の壁は黒く、そこに白い縦書きの文字が表示されています。店舗の案内や看板の一部のようです"}
#        ],
#        "分かれ道":"0"
#        """

        prompt = """
あなたはロボットの前方カメラ画像を解析するAIです。

1. ロボットが通路に沿って移動しています。
3. 通路はどの方向へ続いていますか。
   - 画像左が (0)、画像右が (1)として正規化し、認識できなかった場合は-1としてください
4. 次の形式で出力してください：
```json

  { "x": 0.1}

        """


        res = openai.chat.completions.create(
        model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたはロボットのナビゲーション解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image}"}}
    ]}
],
        temperature=0.0
        )



        outputlist=res.choices[0].message.content.splitlines()
        print(outputlist)
        json_output =  "\n".join(outputlist[1:len(outputlist)-1])
        #return json_output

        try:
            parsed = json.loads(json_output)
            #print(json.dumps(parsed, ensure_ascii=False, indent=2))
            print(parsed)
            return parsed
        except json.JSONDecodeError as e:
            print("err")
            return call_openai_api_path(image)
        

    except openai.RateLimitError as e:
        logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api_path(image)  # 再試行
    except openai.OpenAIError as e:
        logging.error(f"An error occurred: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api_path(image)  # 再試行
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api_path(image)  # 再試行


  

    


#
#cd ./catkin_ws/src/ros_class_yoshizawa/src
#




# 画像をbase64にエンコードする関数
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")



bagname="2025-05-27"
#imagenum="6447"#通路　右へ
#imagenum="6483"#通路 中心やや右へ

#imagenum="7050"#分かれ道

#imagenum="7304"#分かれ道

#imagenum="7225"#分かれ道

#imagenum="6611"#分かれ道


imagenum="7823"

#bagname="2025-05-29-2"
#imagenum="18"#分かれ道


print((bagname,imagenum))

filename=os.path.normpath(os.path.join(os.getcwd(),"../image/bag_image_"+bagname+"_"+imagenum+".jpg"))
#filename=os.path.normpath(os.path.join(os.getcwd(),"../image/"+bagname+"_"+imagenum+".jpg"))

            
base64_image0 = encode_image(filename)






#        prompt = """
#        この画像に写っているものをJSON形式で出力してください。
#        さらに、画像内に分かれ道はありますか。ある場合は1をない場合は0を出力してください。
#        形式は以下の例に従ってください。

#        例:
#        "内容":[
#        {物体: "廊下上のスペース", 特徴: "商業施設やショッピングモールの一部と思われる通路。床は明るめの色で、奥に店舗が続いています"},
#        {物体: "黒い壁と表示", 特徴: "右奥の壁は黒く、そこに白い縦書きの文字が表示されています。店舗の案内や看板の一部のようです"}
#        ],
#        "分かれ道":"0"
#        """


#        res = openai.chat.completions.create(
#        model="gpt-4o",
#        messages=[
#            {
#                "role": "system",
#                "content":  "あなたは画像解析を行い、指定された形式のJSONを出力するアシスタントです。"
#        #           "content": "please use Japanese."
#            },
#                {
#                    "role": "user",
#                    "content": [                
#                        {"type": "text", "text": prompt },
#                        {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image0}"}}                   
#                    ],
#                },
#        ],
#        temperature=0.0
#        )
        #print(res)
        #print(res.choices[0].message.content)


        #print(type( res.choices[0].message.content))












#        outputlist=res.choices[0].message.content.splitlines()

#res=call_openai_api_inter(base64_image0)
#print(res)
#print(res[0]["xy"])
#print(type(res["xy"]))

###########################################################################

raito_view=0
for i in range(5):
    raito_view=raito_view+call_openai_api_path(base64_image0)["x"]#{'x': 0.8}
raito_view=raito_view/5


print(raito_view)



######################################################

for_flag=0
for_list_output=[]
for_list_count=[]
while True:
    output=call_openai_api_inter(base64_image0)#[{'xy': [0.25, 0.5], 'direction': 'left'}, {'xy': [0.75, 0.5], 'direction': 'right'}]
    if output in for_list_output:
        num=for_list_count[for_list_output.index(output)]
        for_list_count[for_list_output.index(output)]=num+1
        if num==1:
            print(output)
            break
    else:
        for_list_output.append(output)
        for_list_count.append(0)

