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


def idx_of_the_nearest(data, value):
    print('value:', type(value))
    if type(value) == float:
        idx = np.argmin(np.abs(np.array(data) - value))
        #print(np.abs(np.array(data) - value))
        return idx
    if type(value) == list:
        idx = [None]*len(value)
        for i in range(len(value)):
            idx[i] = np.argmin(np.abs(np.array(data) - value[i]))
            #idx[i] = [value[i], np.argmin(np.abs(np.array(data) - value[i]))] #としてもよい
            #print(np.abs(np.array(data) - value[i]))
        return idx
    


#
#cd ./catkin_ws/src/ros_class_yoshizawa/src
#


#args = sys.argv
#print(len(args))
#assert len(args)>=2, "you must specify the argument."


# get path
#filename=os.path.normpath(os.path.join(os.getcwd(),args[1]))



#使用するファイル名
bagname="2025-05-29-2"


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
#    if topic=="/videofile/image_raw/compressed":
#        print(i)
#        np_arr = np.fromstring(msg.data, np.uint8)
        #print(np_arr)
        #print(len(np_arr))
#        image_np = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
        #print(image_np)
    if topic=="/pose_6d":
        dtime.append(t.secs+t.nsecs/1000000000)
        dlist.append([msg.pose.pose.position.x, msg.pose.pose.position.y, tf.transformations.euler_from_quaternion((msg.pose.pose.orientation.x, msg.pose.pose.orientation.y, msg.pose.pose.orientation.z, msg.pose.pose.orientation.w))[2]])

    if topic=="/usb_cam/image_raw":

        

        tlist.append(t.secs+t.nsecs/1000000000)

        bridge = CvBridge()
        image_np = bridge.imgmsg_to_cv2(msg, "bgr8")

        imglist.append(image_np)

bag.close()



fin=len(tlist)
print(fin)



#print(dlist)
#print(dtime)


t=tlist[0]


dtimelist=idx_of_the_nearest(dtime, tlist)

placelist=[]

for i in range(len(dtimelist)):
    placelist.append([dlist[dtimelist[i]],dtime[dtimelist[i]]])

print(placelist)

print(len(placelist))






#placelist場所と時間
#imglist画像







# 画像をbase64にエンコードする関数
def encode_image(image_path):

    # OpenCV (numpy) → JPEGバイナリにエンコード
    _, buffer = cv2.imencode(".jpg", image_path)

    # バイナリ → base64文字列
    return base64.b64encode(buffer).decode("utf-8")
 


strjson="["

for i in range(len(placelist)):



    base64_image0 = encode_image(imglist[i])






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

    strjson=strjson+'{"内容":'+json_output+',"場所":'+str(placelist[i][0])+'},'
    
    print(json_output)


strjson=strjson.rstrip(",")+"]"

print(strjson)

    # JSONとしてパースして表示
try:
    parsed = json.loads(strjson)
    print(json.dumps(parsed, ensure_ascii=False, indent=2))
except json.JSONDecodeError as e:
    print(f"エラーメッセージ: {e.msg}")
    print(f"エラー位置: {e.pos}")
    print(f"エラー行番号: {e.lineno}")
    print(f"エラー列番号: {e.colno}")



print(len(strjson))


with open("../json/"+bagname+".json", 'w', encoding='utf-8') as file:
    json.dump(json.loads(strjson), file, ensure_ascii=False, indent=4)  # JSONデータを書き込む



