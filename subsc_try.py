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

def input_wait(coment):
    print(coment+"--enterで1秒後に開始", end="")
    while True:
        if input() == "":  # Enterキーが押されたかチェック
            break
        rospy.sleep(0.1)
    rospy.sleep(1.0)


def move_front():
    input_wait("move_front--enterで移動停止、5秒後以降にenterで再開")
    start_time = rospy.Time.now()
    cmd_vel_pub.publish(front)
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
        rospy.sleep(5.0)
        print(("enterで再開,残り",rospy.Duration(10)-(stop_time-start_time)))
        while True:
            if input() == "":  # Enterキーが押されたかチェック
                break
            rospy.sleep(0.1)
        rstart_time=rospy.Time.now()
        cmd_vel_pub.publish(front)
        rospy.sleep(rospy.Duration(10)-(rstart_time-stop_time))
    cmd_vel_pub.publish(stop)
    print("停止")

def move_back():
    input_wait("move_back--enterで移動停止、5秒後以降にenterで再開")
    start_time = rospy.Time.now()
    cmd_vel_pub.publish(back)
    stop_flag=0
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
        rospy.sleep(5.0)
        print(("enterで再開,残り",rospy.Duration(10)-(stop_time-start_time)))
        while True:
            if input() == "":  # Enterキーが押されたかチェック
                break
        rstart_time=rospy.Time.now()
        cmd_vel_pub.publish(back)
        rospy.sleep(rospy.Duration(10)-(rstart_time-stop_time))
    cmd_vel_pub.publish(stop)
    print("停止")



    
def move_turn(radian):
    input_wait("move_turn--enterで移動停止、5秒後以降にenterで再開"+str(radian))
    if radian >= 0:
        rad=radian
        move=turn_p
    else:
        move=turn_n
        rad=-radian
    move_time=rospy.Duration(rad*10)
    start_time = rospy.Time.now()
    cmd_vel_pub.publish(move)
    stop_flag=0
    print(("start",move_time))
    ################
    while not rospy.is_shutdown():
        if rospy.Time.now() - start_time > move_time:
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
    ##################
#    while rospy.Time.now() - start_time < move_time:
#        print("wait")
#        if input() == "":  # Enterキーが押されたかチェック
#            cmd_vel_pub.publish(stop)
#            stop_flag=1
#            stop_time=rospy.Time.now()
#            print("ok")
#            break
#        rospy.sleep(0.1)  # 0.1秒ごとにチェック

#    rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
#    if rlist:
#        key_input = sys.stdin.readline().strip()
#        rospy.loginfo(f"キー入力検出: {key_input}")
#        break
 #################   

    if stop_flag==1:
        rospy.sleep(5.0)
        print(("enterで再開,残り",move_time-(stop_time-start_time)))
        while True:
            if input() == "":  # Enterキーが押されたかチェック
                break
        rstart_time=rospy.Time.now()
        cmd_vel_pub.publish(move)
        rospy.sleep(move_time-(stop_time-start_time))
    cmd_vel_pub.publish(stop)
    print("停止")

        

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
#rospy.Subscriber("usb_cam/image_raw", Image, callback_usb)
#rospy.Subscriber("videofile/image_raw/compressed", CompressedImage, callback_video)

rospy.Subscriber("/usb_4k/image_raw", Image, callback_usb)

rospy.Subscriber("/map", OccupancyGrid, callback_map)

cmd_vel_pub = rospy.Publisher('/mul_vel_safe', Twist, queue_size = 1)	
stop = Twist()	#こうすることで，Twistのフィールドにアクセス可能
stop.linear.x = 0.0	
stop.angular.z = 0.0
#cmd_vel_pub.publish(front)


front = Twist()	#こうすることで，Twistのフィールドにアクセス可能
front.linear.x = 0.1	#green_lightのTwistでx方向に0.5 m/s
front.angular.z = 0.0

back = Twist()	
back.linear.x = -0.1	
back.angular.z = 0.0

turn_p = Twist()	
turn_p.linear.x = 0.0	
turn_p.angular.z = 0.1  #rad/s

turn_n = Twist()	
turn_n.linear.x = 0.0	
turn_n.angular.z = -0.1  #rad/s



#while x==None:
#    example_func()
#    print("wait")
#    rospy.sleep(1.0)
    ##################################################
    #画像認識
    ################################################

#    if True:     #通路
#        xn=x
#        yn=y
#        zn=z

print("wait")

rospy.wait_for_message("/pose_6d", PoseWithCovarianceStamped)
print("ok")


while image_np==[]:
    rospy.sleep(1.0)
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
    rospy.sleep(1.0)
    print("wait")

print(type(grid))
print(grid.shape)    
#<class 'numpy.ndarray'>
#(4000, 4288) yx


#binary_map = np.where(grid == 100, 1, grid)
#binary_map = np.where(grid == -1, 1, binary_map) 

#plt.imshow(binary_map)
#plt.show()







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

    return best_vec

def call_openai_api_path(image,count):#{'x': 0.8}
    if count ==10:
        return None
    else:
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
                return parsed
            except json.JSONDecodeError as e:
                print("err")
                return call_openai_api_path(image,count+1)
            

        except openai.RateLimitError as e:
            logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_path(image,count+1)  # 再試行
        except openai.OpenAIError as e:
            logging.error(f"An error occurred: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_path(image,count+1)  # 再試行
        except Exception as e:
            logging.error(f"Unexpected error: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_path(image,count+1)  # 再試行

def call_openai_api_inter(image,count):#[{'xy': [0.25, 0.5], 'direction': 'left'}, {'xy': [0.75, 0.5], 'direction': 'right'}]
    print(count)
    if count==10:
        return None
    else:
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



            outputlist=res.choices[0].message.content.splitlines()
            print(outputlist)
            json_output =  "\n".join(outputlist[1:len(outputlist)-1])
            #return json_output

            try:
                parsed = json.loads(json_output)
                #print(json.dumps(parsed, ensure_ascii=False, indent=2))
                return parsed
            except json.JSONDecodeError as e:
                print("err")
                return call_openai_api_inter(image,count+1)
        
        except openai.RateLimitError as e:
            logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
            print(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter(image,count+1)  # 再試行
        except openai.OpenAIError as e:
            logging.error(f"An error occurred: {e}")
            print(f"An error occurred: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter(image,count+1)  # 再試行
        except Exception as e:
            logging.error(f"Unexpected error: {e}")
            print(f"Unexpected error: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter(image,count+1)  # 再試行

def call_openai_api_checkfront(image,count):#{'front': 'n'}
    if count==10:
        return None
    else:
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

            prompt=("""
    左を0右を1としたとき、画像の0.45-0.55の範囲は通路ですか、それとも障害物(壁や店など)ですか？
                        json形式で通路ならy障害物ならnを以下の例に倣って出力してください。
    ```json

    { "front": "y"}
            """ )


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
                return parsed
            except json.JSONDecodeError as e:
                print("err")
                return call_openai_api_checkfront(image,count+1)
        
        except openai.RateLimitError as e:
            logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_checkfront(image,count+1)  # 再試行
        except openai.OpenAIError as e:
            logging.error(f"An error occurred: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_checkfront(image,count+1)  # 再試行
        except Exception as e:
            logging.error(f"Unexpected error: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_checkfront(image,count+1)  # 再試行

  
# 画像をbase64にエンコードする関数
def encode_image(image_path):

    # OpenCV (numpy) → JPEGバイナリにエンコード
    _, buffer = cv2.imencode(".jpg", image_path)

    # バイナリ → base64文字列
    return base64.b64encode(buffer).decode("utf-8")



#地図と画像と位置が受け取れてる


####################################################################################################################################################


cmd_vel_pub.publish(stop)

his_list=[]
inter_flag=0
inter_count=0
node=[[(x,y,z),2]]
node_count=0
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


        rospy.wait_for_message("usb_cam/image_raw", Image)
        image_before=copy.deepcopy(image_np)
        print("image_ok")


        for_list_output=[]
        for_list_count=[]
        none_check=0
        while not rospy.is_shutdown():
            output=call_openai_api_inter(encode_image(image_before),0)#[{'xy': [0.25, 0.5], 'direction': 'left'}, {'xy': [0.75, 0.5], 'direction': 'right'}]
            if output is not None:
                print(("is not None",output))
                if output in for_list_output:
                    num=for_list_count[for_list_output.index(output)]
                    for_list_count[for_list_output.index(output)]=num+1
                    if num==3:
                        break
                else:
                    for_list_output.append(output)
                    for_list_count.append(0)
            else:
                none_check=1
                break
        if none_check==1:
            continue


        #xyz_beforとimage_before、outputに認識結果が入ってる

        print("認識完了",(x_before,y_before,z_before),output,inter_flag)

        if inter_flag==0:
    #[{'xy': [0.25, 0.5], 'direction': 'left'}, {'xy': [0.75, 0.5], 'direction': 'right'}]
            his_list.append([(x_before,y_before,z_before),"path",output,image_before])

            if len(output)==1:             #ここで画像について処理を行って通路なら
                print("通路")

                
                raito_view=output[0]["xy"][0]
                print(raito_view)

                if 0.4<=raito_view<=0.6:
                    
                    move_front()

                elif raito_view<0.4:

        

                    move_turn(view_angle*(0.5-raito_view))
                    rospy.sleep(1.0)

                    move_front()
                else:


                    move_turn(view_angle*(0.5-raito_view))
                    rospy.sleep(1.0)
                    move_front()





                
            else:  #分かれ道
                print("分かれ道発見")
                



                count=0
                vec=0
                for i in output:
                    vec=vec+i["xy"][0]
                    count=count+1
                vec=vec/count
                inter_count=count
                inter_flag=1
        
                print(vec)
                if 0.4<=vec<=0.6:
                    
                    move_front()

                elif vec<0.4:

                    move_turn(view_angle*(0.5-vec))
                    rospy.sleep(1.0)
            

                    move_front()

                else:

                    move_turn(view_angle*(0.5-vec))
                    rospy.sleep(1.0)

                    move_front()

            
        elif inter_flag==1:

            for_list_output=[]
            for_list_count=[]
            if len(output)!=1:

                if len(his_list[-1][2])!=len(output):
                    #分かれ道消えた
                    print("分かれ道数変わった")
                    move_back()
                    inter_flag=2

                else:
                    print("まだ分かれ道見てる")
                    his_list.append([(x_before,y_before,z_before),"inter",output, image_before])
                    move_front()

            else:#分かれ道消えた
                print("分かれ道消えた")
                move_back()
                inter_flag=2
        
        elif inter_flag==2:#ここがノードになる
            print("makenode一つ通路選択")

            node.append([his_list[-1][0],len(his_list[-1][2])+1])



            inter_flag=3

            
            #view_angle*(0.5-his_list[-1][2][inter_count-1]["xy"][0])
            set_angle=view_angle*(0.5-his_list[-1][2][inter_count-1]["xy"][0])
            print(his_list[-1][2])
            print(set_angle)
            move_turn(set_angle)


        elif inter_flag==3:
    #{'front': 'n'}call_openai_api_checkfront(image)
            print("今向いてる通路は",end="")

            check_list=[0,0]#y,n
            none_front_check=0
            while not rospy.is_shutdown():
                output_front=call_openai_api_checkfront(image_before,0)
                
                if output_front is not None:
                    if output_front["front"]=="y":
                        check_list[0]=check_list[0]+1
                    else:
                        check_list[1]=check_list[1]+1
                    if check_list[0]==5:
                        front_check=0
                        break
                    if check_list[1]==5:
                        front_check=1
                        break
                else:
                    none_front_check=1
                    break
            
            if none_front_check==1:
                continue

            if front_check==0:
                print("前空いてる")
                move_front()
                inter_flag=0
            else:
                print("進めないので元の角度へ")
                inter_count=inter_count-1
                inter_flag=4
                move_turn(-set_angle)


        elif inter_flag==4:#ここがノードになる
            print("nodeから一つ減らして、次の角度へ")


            node[-1][1]=node[-1][1]-1



            inter_flag=3

            print(his_list[-1][2])
            print(set_angle)
            #view_angle*(0.5-his_list[-1][2][inter_count-1]["xy"][0])
            set_angle=view_angle*(0.5-his_list[-1][2][inter_count-1]["xy"][0])
            move_turn(set_angle)
        

    print("中止。")


except KeyboardInterrupt:
    print("\nプログラムが中断されました。後処理を実行します。")
    array1=np.array(his_list, dtype=object)
    array2=np.array(node, dtype=object)
    np.savez_compressed('compressed_arrays', array1=array1, array2=array2)






        




