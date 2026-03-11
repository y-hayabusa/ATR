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




#こっちがよい
imG=cv2.imread("./map.pgm",cv2.IMREAD_GRAYSCALE)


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


def convert_x(x):
    print((x,int((x-x0)/resolution)))
    return int((x-x0)/resolution)

def convert_y(y):
    print((y,height-int((y-y0)/resolution)))
    return height-int((y-y0)/resolution)


def near(x, y):
    offsets = [
        (-1, -1), (0, -1), (1, -1),
        (-1,  0),  (0,0),  (1,  0),
        (-1,  1), (0,  1), (1,  1),
        (0, -2), (-2, 0), (2, 0), (0, 2)
    ]
    return [(x + dx, y + dy) for dx, dy in offsets]




binary_map = np.where(imG >= 250, 1, 0)  # 0が障害物 1が空間

count=0
while True:
    p_x=convert_x(count)
    n_x=convert_x(-count)

    if 0<= p_x < width:
        for i in range(len(binary_map)):
            binary_map[i][p_x]=2
   
    if 0<= n_x < width:
        for i in range(len(binary_map)):
            binary_map[i][n_x]=2

    if (p_x<0 or p_x>width)and(n_x<0 or n_x>width):
        break

    count=count+1

count=0
while True:
    p_y=convert_y(count)
    n_y=convert_y(-count)

    if 0<= p_y < height:
        for i in range(len(binary_map[0])):
            binary_map[p_y][i]=2
   
    if 0<= n_y < height:
        for i in range(len(binary_map[0])):
            binary_map[n_y][i]=2

    if (p_y<0 or p_y>height)and(n_y<0 or n_y>height):
        break

    count=count+1
        



for j in near(convert_y(0),convert_x(0)):
    binary_map[j[0]][j[1]]=3



b=plt.imshow(binary_map)
plt.colorbar(b)
plt.show()



#ここまでグリッド作成＆表示



# JSONファイルを開いて読み込む
with open("../json/"+bagname+"_new.json", 'r', encoding='utf-8') as file:
    data = json.load(file)




for i in data["詳細"]:
  #  binary_map[convert_y(round(i["場所"][1]))][convert_x(round(i["場所"][0]))]=4
    try:
        for j in near(convert_y(round(i["場所"][1])),convert_x(round(i["場所"][0]))):
            binary_map[j[0]][j[1]]=4
    except:
        continue
b=plt.imshow(binary_map)
plt.colorbar(b)
plt.show()