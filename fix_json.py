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


# JSONファイルを開いて読み込む
with open("../json/"+bagname+".json", 'r', encoding='utf-8') as file:
    data = json.load(file)



list0=[]
list1=[]
list2=[]

list1_0=[]
list1_1=[]
list1_2=[]


for i in data["詳細"]:
    if i["画像"]!="無し": 
        try:
            number=int(i["画像"]["分かれ道"])
        except ValueError as e:
            number=2

        if number==0:
            list0.append(i["番号"])
        elif number==1:
            list1.append(i["番号"])
        else:
            list2.append(i["番号"])

        try:
            number1=i["画像"]["位置"]
        except ValueError as e:
            number1=2

        if number1=="通路":
            list1_0.append(i["番号"])
        elif number1=="広場":
            list1_1.append(i["番号"])
        else:
            list1_2.append(i["番号"])


data["概要"]["分かれ道"]["無"]=list0
data["概要"]["分かれ道"]["有"]=list1
data["概要"]["分かれ道"]["例外"]=list2

data["概要"]["位置"]["通路"]=list1_0
data["概要"]["位置"]["広場"]=list1_1
data["概要"]["位置"]["例外"]=list1_2

###################################################################
#newlist=[]
#j=0
#for i in data["詳細"]:
#    if i["番号"]==j:
#        newlist.append(i)
#    else:
#        for n in range(i["番号"]-j):
#            print(j+n)
#            print({"番号":str(j+n),"画像":"無し","場所":"無し","グラフ":"無し"})
#            newlist.append({"番号":str(j+n),"画像":"無し","場所":"無し","グラフ":"無し"})
#        newlist.append(i)
#    j=i["番号"]+1

#data["詳細"]=newlist       


#print(newlist[400])
#print(data["詳細"][400])




#print(newlist)


#with open("../json/"+bagname+"_new.json", 'w', encoding='utf-8') as file:
#    json.dump(data, file, ensure_ascii=False, indent=4)  # JSONデータを書き込む


#load  jsonを読み込み
#loads　jsonを変換
#dump  jsonで保存
#dumps  jsonへ変換して出力


#[400, 1343, 1344, 1345, 1346, 1347, 1348, 1349, 1352, 1353, 1354, 1356, 1358, 1359, 1361, 1363, 1366, 1368, 1371, 1377, 1379, 1383, 1386, 1387, 1393, 1396, 1399, 1406, 1409, 1412, 2707, 3192, 3193, 3194, 3195, 3196, 3197, 3198, 3200, 3202, 3203, 3206, 3208, 3209, 3211, 3213, 3217, 3218, 3221, 3226, 3232, 4013, 5599, 7251]

#####################################################
newlist = []
j = 0
for i in data["詳細"]:
    num = int(i["番号"])
    if num == j:
        newlist.append(i)
    else:
        for n in range(num - j):
            newlist.append({
                "番号": j + n,
                "画像": "無し",
                "場所": "無し",
                "グラフ": "無し"
            })
        newlist.append(i)
    j = num + 1

data["詳細"] = newlist

filename = f"../json/{bagname}_new.json"
print("保存先:", filename)
print("詳細の件数:", len(newlist))

with open(filename, 'w', encoding='utf-8') as file:
    json.dump(data, file, ensure_ascii=False, indent=4)

# 保存後に再読込して確認
with open(filename, 'r', encoding='utf-8') as file:
    saved = json.load(file)
print("保存後の件数:", len(saved["詳細"]))


print(saved["詳細"][400])