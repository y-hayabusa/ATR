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

import copy




#5598がない

from geometry_msgs.msg import PoseWithCovarianceStamped
from sensor_msgs.msg import Image
from sensor_msgs.msg import CompressedImage
from nav_msgs.msg import OccupancyGrid


#
#cd ./catkin_ws/src/ros_class_yoshizawa/src
#

x=y=z=None
image_np=[]
map=width= height= resolution= x0= y0= None
grid=[]

def callback_pose(msg):
    global x,y,z
    # メッセージは message に入っています
    # タイプはstd_msgs/Stringなので、テキストはmessage.dataに入っています
    #rospy.loginfo("I heard %s", [msg.pose.pose.position.x, msg.pose.pose.position.y, tf.transformations.euler_from_quaternion((msg.pose.pose.orientation.x, msg.pose.pose.orientation.y, msg.pose.pose.orientation.z, msg.pose.pose.orientation.w))[2]])
    x=msg.pose.pose.position.x
    y=msg.pose.pose.position.y
    z=tf.transformations.euler_from_quaternion((msg.pose.pose.orientation.x, msg.pose.pose.orientation.y, msg.pose.pose.orientation.z, msg.pose.pose.orientation.w))[2]




def callback_usb(msg):
    global image_np
    bridge = CvBridge()
    image_np = bridge.imgmsg_to_cv2(msg, "bgr8")

def callback_video(msg):
    global image_np
    np_arr = np.fromstring(msg.data, np.uint8)
    image_np = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)


def callback_map(msg):
    global map, width, height, resolution, x0, y0, grid

    map=msg.data
    data = np.array(msg.data, dtype=np.int8)
    grid = data.reshape((msg.info.height, msg.info.width))

    width=msg.info.width
    height=msg.info.height

    resolution=msg.info.resolution
    #m/cell

    x0=msg.info.origin.position.x
    y0=msg.info.origin.position.y



  # この時点でずっとコールバックされ続ける
rospy.Subscriber("pose_6d", PoseWithCovarianceStamped, callback_pose)


#どっちか
rospy.Subscriber("usb_cam/image_raw", Image, callback_usb)
#rospy.Subscriber("videofile/image_raw/compressed", CompressedImage, callback_video)



rospy.Subscriber("/map", OccupancyGrid, callback_map)


rospy.init_node('example_node')
while x==None:
#    example_func()
    print("wait")
    ##################################################
    #画像認識
    ################################################

#    if True:     #通路
#        xn=x
#        yn=y
#        zn=z

print("ok")


while image_np==[]:
    print(x,y,z)

#cv2.imshow('Sample Image', image_np)

# キー入力を待つ
#cv2.waitKey(0)
# ウィンドウを閉じる
#cv2.destroyAllWindows()

print(type(image_np))

print(image_np.shape)

#<class 'numpy.ndarray'>
#(1080, 1920, 3)


while grid==[]:
    print("wait")

print(type(grid))
print(grid.shape)    
#<class 'numpy.ndarray'>
#(4000, 4288) yx


binary_map = np.where(grid == 100, 1, grid)
binary_map = np.where(grid == -1, 1, binary_map) 

#plt.imshow(binary_map)
#plt.show()





def convert_x(x):
    return int((x-x0)/resolution)

#(x+100)/0.05000000074505806

def convert_y(y):
#    return height-int((y-y0)/resolution)#pgm
    return int((y-y0)/resolution)#トピックから


def nearest_obstacle_direction(occ_map, x, y, z, num_directions=360, max_range=100):
    """
    グリッドマップ上の点 (x, y) から最も近い障害物の方向を探索し、
    その障害物に直交する2方向のうち、現在の向き z に近い方を返す。

    Parameters
    ----------
    occ_map : np.ndarray
        0 = free, 1 = obstacle の2次元マップ
    x, y, z : float
        座標 (x, y) と向き z [rad]
    num_directions : int
        角度分解能（例：360なら1度刻み）
    max_range : float
        探索の最大距離（セル単位）

    Returns
    -------
    best_vec : float
        現在の向き z に最も近い「自由方向」の角度 [rad]
    """

    h, w = occ_map.shape
    directions = np.linspace(0, np.pi, num_directions, endpoint=False)  # 半円分探索
    min_list = []

    for theta in directions:
        # theta 方向の距離
        dist_forward = np.inf
        for r in np.linspace(0, max_range, int(max_range * 2)):
            xi = int(round(x + r * np.cos(theta)))
            yi = int(round(y + r * np.sin(theta)))
            if xi < 0 or yi < 0 or xi >= w or yi >= h:
                break
            if occ_map[yi, xi] == 1:
                dist_forward = r
                break

        # 反対方向 (theta + π) の距離
        dist_backward = np.inf
        for r in np.linspace(0, max_range, int(max_range * 2)):
            xi = int(round(x + r * np.cos(theta + np.pi)))
            yi = int(round(y + r * np.sin(theta + np.pi)))
            if xi < 0 or yi < 0 or xi >= w or yi >= h:
                break
            if occ_map[yi, xi] == 1:
                dist_backward = r
                break

        # 合計距離を保存
        min_list.append([theta, dist_forward + dist_backward])

    # 最も近い障害物方向（=距離が最短）
    min_idx = np.argmin([d[1] for d in min_list])
    vec = min_list[min_idx][0]

    # その方向に直交する2方向（左右）
    vec_list = [(vec + np.pi / 2) % (2 * np.pi), (vec - np.pi / 2) % (2 * np.pi)]

    # 現在の向き z に最も近い方を選択
    def angle_diff(a, b):
        return abs((a - b + np.pi) % (2 * np.pi) - np.pi)

    best_vec = vec_list[np.argmin([angle_diff(v, z) for v in vec_list])]

    if best_vec>=np.pi:
        best_vec=best_vec-2*np.pi

    return best_vec


#                29.20935644618911,
#                -5.0574299633127975,
#                -3.0554244077628323

print(convert_x(29.20935644618911))
print(convert_y(-5.0574299633127975))
print(-3.0554244077628323)

print(nearest_obstacle_direction(binary_map,convert_x(29.20935644618911),convert_y(-5.0574299633127975),-3.0554244077628323))


plt.imshow(binary_map)
plt.show()