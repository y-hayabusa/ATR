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
import time
import keyboard

import select





#5598がない

from geometry_msgs.msg import PoseWithCovarianceStamped
from sensor_msgs.msg import Image
from sensor_msgs.msg import CompressedImage
from nav_msgs.msg import OccupancyGrid
from geometry_msgs.msg import Twist	#速度コマンドをもつ



#
#cd ./catkin_ws/src/ros_class_yoshizawa/src
#






x=y=z=None
image_np=[]
map=width= height= resolution= x0= y0= None
grid=[]


###########################################################
#カメラの画角rad
view_angle=2
#############################################################

#print()

rospy.init_node('example_node')
     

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


#どっちか　ここ変更するだけでいい#############################################################################
image_topic=("usb_cam/image_raw", Image, callback_usb)
#image_topic=("videofile/image_raw/compressed", CompressedImage, callback_video)
#image_topic=("/usb_4k/image_raw", Image, callback_usb)
#########################################################################################



rospy.Subscriber(*image_topic)






rospy.Subscriber("/map", OccupancyGrid, callback_map)

cmd_vel_pub = rospy.Publisher('/mul_vel_safe', Twist, queue_size = 1)	
stop = Twist()	#こうすることで，Twistのフィールドにアクセス可能
stop.linear.x = 0.0	
stop.angular.z = 0.0
#cmd_vel_pub.publish(front)


front = Twist()	#こうすることで，Twistのフィールドにアクセス可能
front.linear.x = 0.1	#green_lightのTwistでx方向に0.5 m/s
front.angular.z = 0.0

front_l = Twist()	
front_l.linear.x = 0.1	
front_l.angular.z = 0.05  #rad/s

front_r = Twist()	
front_r.linear.x = 0.1	
front_r.angular.z = -0.05  #rad/s

turn_l = Twist()	
turn_l.linear.x = 0.1	
turn_l.angular.z = 0.1  #rad/s

turn_r = Twist()	
turn_r.linear.x = 0.1	
turn_r.angular.z = -0.1  #rad/s




print("wait_pose")

rospy.wait_for_message("/pose_6d", PoseWithCovarianceStamped)
print("ok")

print("wait_image")
rospy.wait_for_message(*(image_topic[:2]))

print(type(image_np))

print(image_np.shape)

print("ok")

#<class 'numpy.ndarray'>
#(1080, 1920, 3)

print("wait_map")
rospy.wait_for_message("/map", OccupancyGrid)

print(type(grid))
print(grid.shape)    
#<class 'numpy.ndarray'>
#(4000, 4288) yx

print("ok")


#binary_map = np.where(grid == 100, 1, grid)
#binary_map = np.where(grid == -1, 1, binary_map) 

#plt.imshow(binary_map)
#plt.show()



#通路とか分かれ道の感じ方るーとぱーすの作成
#アクション分けた理由


#ルートパースペクティブ
#分かれ道がなくても、通路の見え方としてどう感じるか




#アクションの出力


def call_openai_image(image,prompt):
    res = openai.chat.completions.create(
    model="gpt-4o",
    messages = [
        {"role": "system", "content": "あなたは画像解析AIです。"},
        {"role": "user", "content": [
            {"type": "text", "text": prompt}, 
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image}"}}
        ]}
    ],
            temperature=0.0
            )

    return res.choices[0].message.content.splitlines()

def call_openai_str(prompt):
    res = openai.chat.completions.create(
    model="gpt-4o",
    messages = [
        {"role": "system", "content": "あなたは文章理解AIです。"},
        {"role": "user", "content": [ {"type": "text", "text": prompt}]}
    ],
    temperature=0.0
    )

    return res.choices[0].message.content.splitlines()

def path1(image):
    print("do_path1")
    prompt="通路は画像のどの方向へ続いていますか。正面、やや左、やや右、真左、真右のどれですか。"
    res=call_openai_image(image,prompt)[0]
    print(res)

    prompt="以下の二重鍵括弧内の文に「正面」、「やや左」、「やや右」、「真左」、「真右」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「正面」の場合は1、「やや左」の場合は2、「やや右」の場合は3、「真左」の場合は4、「真右」の場合は5を出力してください。「「"+res+"」」"
    res=call_openai_str(prompt)
    try:
        output=int(res[0])
        print(output)
        return output
    except ValueError:
        return path1(image)

def path2(image):
    print("do_path2")
    prompt="ロボットをこの場所から通路に沿って移動させます。ロボットはこの写真の場所から、このまま直進できますか？それとも、左または右に緩やかにむきを変えた方がいいですか？または、行き止まりや曲がり角で左または右に向きを変える必要がありますか？"
    res=call_openai_image(image,prompt)[0]
    print(res)

    prompt="以下の二重鍵括弧内の文に「直進」、「左に緩やかに向きを変える」、「右に緩やかに向きを変える」、「行き止まりや曲がり角で左に向きを変える」、「行き止まりや曲がり角で左に向きを変える」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「直進」の場合は1、「左に緩やかに向きを変える」の場合は2、「右に緩やかに向きを変える」の場合は3、「行き止まりや曲がり角で左に向きを変える」の場合は4、「行き止まりや曲がり角で右に向きを変える」の場合は5を出力してください。「「"+res+"」」"
    res=call_openai_str(prompt)
    try:
        output=int(res[0])
        print(output)
        return output
    except ValueError:
        return path2(image)

def near_far(image): #{'left': 'far', 'right': 'near'}
    print("do_near_far")
    prompt = """
1. 画像から左側の壁と右側の壁を検出する。
2. 左右の壁の相対距離を分類する（near / mid / far）。
出力形式はjsonで

```json

{ "left": "near", "right":"far"}
"""
    res=call_openai_image(image,prompt)


    json_output =  "\n".join(res[1:len(res)-1])
    try:
        output=json.loads(json_output)
        print(output)
        return output
    except json.JSONDecodeError:
        return near_far(image)

def call_openai_api(image):
    res_count1={0:0,1:0,2:0,3:0,4:0,5:0}
    res_count2={0:0,1:0,2:0,3:0,4:0,5:0}
    while not rospy.is_shutdown():
        ans=path1(image)
        res_count1[ans]=res_count1[ans]+1
        if res_count1[ans]>=3:
            result1=ans
            break
    print("result_1="+str(result1))
    while not rospy.is_shutdown():
        ans=path2(image)
        res_count2[ans]=res_count2[ans]+1
        if res_count2[ans]>=3:
            result2=ans
            break
    print("result_2="+str(result2))
    
    if (result1,result2)==(2,3) or (result1,result2)==(3,2) or (result1,result2)==(4,5) or (result1,result2)==(5,4):
        result=1
    else:
        result=max(result1,result2)
        if result>=2:
            res_count_n_f={}
            while not rospy.is_shutdown():
                ans_json=near_far(image)
                ans=str(ans_json)
                if ans in res_count_n_f:
                    res_count_n_f[ans]=res_count_n_f[ans]+1
                else:
                    res_count_n_f[ans]=1

                if res_count_n_f[ans]>=3:
                    print("result_n_f="+ans)
                    break
            
            if (ans_json["left"]=="near")and((result==2)or(result==4)):
                result=1
            if (ans_json["right"]=="near")and((result==3)or(result==5)):
                result=1
        
    print("result_fin="+str(result))
    return result

def input_wait(comment):
    print(comment + "--enterで1秒後に開始", end="", flush=True)

    while not rospy.is_shutdown():
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            key_input = sys.stdin.readline().strip()
            rospy.loginfo(f"キー入力検出: {key_input}")
            break

    rospy.sleep(1.0)

def move(to):
    input_wait(str(to)+"--enterで移動停止、enterで再開")
    start_time = rospy.Time.now()
    cmd_vel_pub.publish(to)
    stop_flag=0
#    while rospy.Time.now() - start_time < rospy.Duration(10):
#        if input() == "":  # Enterキーが押されたかチェック
#            cmd_vel_pub.publish(stop)
#            stop_flag=1
#            stop_time=rospy.Time.now()
#            break
#        rospy.sleep(0.1)  # 0.1秒ごとにチェック
    print("start10s")
    while not rospy.is_shutdown():
        if rospy.Time.now() - start_time > rospy.Duration(10):
            rospy.loginfo("10秒経過")
            break
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            key_input = sys.stdin.readline().strip()
            rospy.loginfo(f"キー入力検出: {key_input}")
            cmd_vel_pub.publish(stop)
            stop_flag=1
            stop_time=rospy.Time.now()
            break
        rospy.sleep(0.1)

    if stop_flag==1:
        rospy.sleep(1.0)
        print(("enterで再開,残り",rospy.Duration(10)-(stop_time-start_time)))
        while not rospy.is_shutdown():
            rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
            if rlist:
                key_input = sys.stdin.readline().strip()
                rospy.loginfo(f"キー入力検出: {key_input}")
                break
            rospy.sleep(0.1)
        cmd_vel_pub.publish(to)
        rospy.sleep(rospy.Duration(10)-(stop_time-start_time))
    cmd_vel_pub.publish(stop)
    print("停止")

# 画像をbase64にエンコードする関数
def encode_image(image_path):

    # OpenCV (numpy) → JPEGバイナリにエンコード
    _, buffer = cv2.imencode(".jpg", image_path)

    # バイナリ → base64文字列
    return base64.b64encode(buffer).decode("utf-8")



#地図と画像と位置が受け取れてる


####################################################################################################################################################


cmd_vel_pub.publish(stop)


#graph = {
#'A': ['B', 'C'],
#'B': ['D', 'E'],
#'C': ['F'],
#'D': [],
#'E': ['F'],
#'F': []
#}
graph={}
set_angle=0

try:
    while not rospy.is_shutdown():#koko
        print("start")
        input_wait("ループ開始")
        cmd_vel_pub.publish(stop)
        rospy.sleep(1.0)
        
        x_before=x
        y_before=y
        z_before=z
        image_flag=0
        print("image_wait")
#        while image_flag==0:
#            if (image_before!=image_np).any:
#                image_before=copy.deepcopy(image_np)
#                image_flag=1
#            print("まだ")
#            rospy.sleep(1.0)


        rospy.wait_for_message(*(image_topic[:2]))
        image_before=copy.deepcopy(image_np)
        print("image_ok")

###########################################################################
     #   movenum=call_openai_api(encode_image(image_before))
        movenum=path1(encode_image(image_before))
###################################################################

        # 画像を表示
        cv2.imshow('Image', image_before)

        # キー入力待ち
        cv2.waitKey(0)

        # ウィンドウを閉じる
        cv2.destroyAllWindows()


        if movenum==0:
            print("どの通路も認識できなかった")

        elif movenum==1:
            print("直進")
            move(front)
        
        elif movenum==2:
            print("左前")
            move(front_l)

        elif movenum==3:
            print("右前")
            move(front_r)

        elif movenum==4:
            print("左回転")
            move(turn_l)

        elif movenum==5:
            print("右回転")
            move(turn_r)

        else:
            print(movenum)

        
        input_wait("次の認識へ")


    print("\nプログラムが中断されました。後処理を実行します。")

except KeyboardInterrupt:
    print("\nプログラムが中断されました。後処理を実行します。")







        




