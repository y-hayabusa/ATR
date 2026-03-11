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

import numpy as np
from skimage.draw import line



  


#
#cd ./catkin_ws/src/ros_class_yoshizawa/src
#





























bagname="2025-05-27"


filename=os.path.normpath(os.path.join(os.getcwd(),"../bag/"+bagname+".bag"))



print(filename)

# read from bag file
bag = rosbag.Bag(filename)

i=0

tlist=[]
imglist=[]
dtime=[]
dlist=[]

for topic, msg, t in bag.read_messages():



    if topic=="/map":

        map=msg.data

        width=msg.info.width
        height=msg.info.height

        resolution=msg.info.resolution
        #m/cell

        x0=msg.info.origin.position.x
        y0=msg.info.origin.position.y

        break



bag.close()

def convert_x(x):
    return int((x-x0)/resolution)

#(x+100)/0.05000000074505806

def convert_y(y):
    return height-int((y-y0)/resolution)

#4000-(y+100)/0.05000000074505806


#15.440682257557103,           2300
#-1.45269301703721,            2040


#22 -4


#2400 2050


#           13.162663556662064,
#                -0.8859732420743176,
#2260
#2020





#resolution: 0.05000000074505806
#width: 4288
#height: 4000
#origin:
#  position:
#    x: -100.0
#    y: -100.0
#    z: 0.0
#  orientation:
#    x: 0.0
#    y: 0.0
#    z: 0.0
#    w: 1.0

data = np.array(map, dtype=np.int8)
grid = data.reshape((height, width))
#grid = data.reshape((width,height)) これ絶対ダメ





binary_map = np.where(grid == 100, 1, grid)
binary_map = np.where(grid == -1, 1, binary_map) 
#障害物未知1空間0








#b=plt.imshow(binary_map)
##plt.colorbar(b)
#plt.show()



#こっちがよい
imG=cv2.imread("./map.pgm",cv2.IMREAD_GRAYSCALE)
binary_pgm = np.where(imG >= 250, 1, 0)  # 0が障害物 1が空間


# 新規ウインドウ作成
fig = plt.figure()

# flg全体をX*Yに分割し、plot位置に画像を配置する。
X = 1
Y = 2


# imgの表示
imgplot = 1
ax1 = fig.add_subplot(X, Y, imgplot)
# タイトルの設定
ax1.set_title("topic",fontsize=20)
plt.imshow(binary_map)


# img2の表示
img2plot =  2
ax2 = fig.add_subplot(X, Y, img2plot)
# タイトルの設定
ax2.set_title("pgm",fontsize=20)
plt.imshow(binary_pgm)

#plt.show()





# 画像をbase64にエンコードする関数
def encode_image(image_path):

    # OpenCV (numpy) → JPEGバイナリにエンコード
    _, buffer = cv2.imencode(".jpg", image_path)

    # バイナリ → base64文字列
    return base64.b64encode(buffer).decode("utf-8")
######################################################################################################################################################################################


def call_openai_api(image):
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
        この画像に写っているものについて具体的に詳しく説明してください。
        さらに、画像内に分かれ道はありますか。ある場合は1をない場合は0を出力してください。
        また、画像を撮った位置は、通路ですか、それとも広場ですか。通路、または広場のどちらかで答えてください。
        形式は以下の例に従ってください。

        例:
        "内容":"",
        "分かれ道":"0"
        "位置":"広場"
        """


        res = openai.chat.completions.create(
        model="gpt-4o",
    messages=[
        {"role": "system", "content": "あなたはロボット地図解析AIです。"},
        {"role": "user", "content": [
            {"type": "text", "text": "このバイナリマップの通行可能領域を解析してください"},
            {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{image}"}}
        ]}
    ],
        temperature=0.0
        )



        outputlist=res.choices[0].message.content.splitlines()
        return outputlist
    except openai.RateLimitError as e:
        logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api(image)  # 再試行
    except openai.OpenAIError as e:
        logging.error(f"An error occurred: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api(image)  # 再試行
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api(image)  # 再試行


#print(call_openai_api(encode_image(imG)))



bagname2="2025-05-27"
imagenum="7751"




print((bagname2,imagenum))

filename=os.path.normpath(os.path.join(os.getcwd(),"../image/bag_image_"+bagname2+"_"+imagenum+".jpg"))
#filename=os.path.normpath(os.path.join(os.getcwd(),"../image/"+bagname+"_"+imagenum+".jpg"))


def encode_image2(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


base64_image0 = encode_image2(filename)


#            "場所": [
#                11.466170784870267,
#                -0.29804663940169324,
#                2.5731906717913553

"""
                6.38837458194262,
                0.46151242923227814,
                2.6715440840399687
"""


def convert_x(x):
    return int((x-x0)/resolution)

#(x+100)/0.05000000074505806

def convert_y(y):
    return height-int((y-y0)/resolution)



def call_openai_api2(map,image):
    try:
        # GPT APIを呼び出し


        prompt = """
一枚目の画像は、建物内の占有格子点地図です。
地図の左上を(y=0,x=0)としたときy="""+str(convert_y(1.4886866244318289))+",x="+str(convert_x(4.8125093846423095))+"の点から角度"+str(2.0076356770187893)+"""を向いています。ロボットが安全に直進できますか"""
#        さらに、画像内に分かれ道はありますか。ある場合は1をない場合は0を出力してください。
#        形式は以下の例に従ってください。

#        例:
#        "内容":[
#        {"物体": "廊下上のスペース", "特徴": "商業施設やショッピングモールの一部と思われる通路。床は明るめの色で、奥に店舗が続いています"},
#        {"物体": "黒い壁と表示", "特徴": "右奥の壁は黒く、そこに白い縦書きの文字が表示されています。店舗の案内や看板の一部のようです"}
#        ],
#        "分かれ道":"0"
        




        res = openai.chat.completions.create(
        model="gpt-4o",
    messages=[
        {"role": "system", "content": "あなたはロボット地図解析AIです。"},
        {"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{map}"}},
  #          {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{image}"}}
        ]}
    ],
        temperature=0.0
        )



        outputlist=res.choices[0].message.content.splitlines()
        return outputlist
    except openai.RateLimitError as e:
        logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api(image)  # 再試行
    except openai.OpenAIError as e:
        logging.error(f"An error occurred: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api(image)  # 再試行
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_api(image)  # 再試行

print(call_openai_api2(encode_image(imG),base64_image0))