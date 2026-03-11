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

from datetime import datetime





#5598がない

from geometry_msgs.msg import PoseWithCovarianceStamped
from sensor_msgs.msg import Image
from sensor_msgs.msg import CompressedImage
from nav_msgs.msg import OccupancyGrid
from geometry_msgs.msg import Twist	#速度コマンドをもつ
from std_msgs.msg import String
from std_msgs.msg import Bool


#
#cd ./catkin_ws/src/ros_class_yoshizawa/src
#


logging.basicConfig(level=logging.INFO)

record=[]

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

def target_point_on_circle(x, y, theta_n, theta_t, radius=1.0):
    """
    現在位置 (x, y)、現在向き theta_n、
    相対角 theta_t を入力として、
    距離 radius の円上の座標を返す

    角度はすべてラジアン
    """
    theta = theta_n + theta_t
    x_out = x + radius * math.cos(theta)
    y_out = y + radius * math.sin(theta)
    z_out = math.degrees(theta)
    return x_out*1000, y_out*1000, z_out     

def callback_pose(msg):
    global x,y,z
    # メッセージは message に入っています
    # タイプはstd_msgs/Stringなので、テキストはmessage.dataに入っています
    #rospy.loginfo("I heard %s", [msg.pose.pose.position.x, msg.pose.pose.position.y, tf.transformations.euler_from_quaternion((msg.pose.pose.orientation.x, msg.pose.pose.orientation.y, msg.pose.pose.orientation.z, msg.pose.pose.orientation.w))[2]])
    x=msg.pose.pose.position.x
    y=msg.pose.pose.position.y
    z=tf.transformations.euler_from_quaternion((msg.pose.pose.orientation.x, msg.pose.pose.orientation.y, msg.pose.pose.orientation.z, msg.pose.pose.orientation.w))[2]

def callback_occlusion(msg):
    global occlusion

    occlusion=msg

def callback_caution(msg):
    global caution

    caution=msg    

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

def call_openai_image_branches(image_b64):
    rospy.loginfo("call_openai_image_branches")
    #prompt = ( 
#        "あなたはロボットの前方カメラ画像を解析するAIです。\n"
#        "画像を見て、この地点から見える通路の分岐（branch）をすべて列挙してください。\n"
#        "出力は厳密なJSON形式のみで、次のフォーマットに従ってください。\n"
#        "{" + '"branches": ["straight","left","right"]' + "}\n"
#        "可能な方向の語は 'straight' (正面に続く通路), 'left' (左方向に通路), 'right' (右方向に通路), 'dead_end' (行き止まり) のいずれかです。\n"
#        "画像は後で与えられます。画像の中の通路入口（幅があり進入可能な領域）を 'branches' に含めてください。\n"
#    )
    prompt = (
"""
あなたは移動ロボットのための視覚シーン解析AIです。
人物については特定せずに、画像内の通路について以下の点を説明してください
この画像は高さ1.0 mに取り付けられ、垂直画角90度です。

画像内に存在する**通路（Corridor）をすべて検出してください。

各通路の情報を次の形式でJSON出力してください。

出力は必ず純粋なJSON配列のみで、説明文や注釈を含めてはいけません。

例:
{"path":[
  {
    "id": 1,
    "direction": "straight"
  },
  {
    "id": 2,
    "direction": "left"
  }
]}

補足:
direction は中心線が主に向かう方向を "left", "right", "straight" のいずれかで表してください。

通路が検出できない場合は{"path":[]}を出力してください。

        """
    )
    for attempt in range(10):
        try:
            res = openai.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "あなたは画像解析AIです。"},
                    {"role": "user", "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
                    ]}
                ],
                temperature=0.0,
                max_tokens=300
            )
            text = res.choices[0].message.content
            start = text.find('{')
            end = text.rfind('}')
            if start == -1 or end == -1:
                rospy.loginfo("GPT did not return JSON object for branches. retry")

    #            return []
                continue
            json_text = text[start:end+1]
            parsed = json.loads(json_text)#{'path': [{'id': 1, 'direction': 'straight'}]}とか{'path': []}

            if 'path' in parsed and isinstance(parsed['path'], list):
                if len(parsed["path"])==0:#"{" + '"branches": ["straight","left","right"]' + "}\n"
                    parsed={"branches": ["dead_end"]}
                else:
                    branche=[]
                    for i in parsed["path"]:
                        branche.append(i["direction"])
                    parsed={"branches": branche}
            else:
                rospy.loginfo("miss_type retry")
                continue                
            if 'branches' in parsed and isinstance(parsed['branches'], list):
                dirs = []
                for d in parsed['branches']:
                    ds = d.lower().strip()
                    if ds in ('straight','left','right','dead_end'):
                        dirs.append(ds)
                rospy.loginfo(dirs)
                return dirs
            else:
                rospy.loginfo("output_null retry")
                continue
                #return []
        except Exception as e:
            rospy.logwarn(f"call_openai_image_branches error: {e}")
            #return []
    rospy.logwarn("call_openai_image_branches: max retries exceeded. Fallback to 'straight'.")
    return None
#    return ["straight"]

# この時点でずっとコールバックされ続ける
rospy.Subscriber("pose_6d", PoseWithCovarianceStamped, callback_pose)

rospy.Subscriber("robot_occlusion", Bool, callback_occlusion)

rospy.Subscriber("robot_caution", Bool, callback_caution)


#どっちか　ここ変更するだけでいい#############################################################################
#image_topic=("usb_cam/image_raw", Image, callback_usb)
#image_topic=("videofile/image_raw/compressed", CompressedImage, callback_video)
#image_topic=("/usb_4k/image_raw", Image, callback_usb)
image_topic=("/mjpeg_capture/image/compressed", CompressedImage, callback_video)

#########################################################################################

rospy.Subscriber(*image_topic)

rospy.Subscriber("/map", OccupancyGrid, callback_map)

tos_msg_pub = rospy.Publisher('/tos_message', String, queue_size = 1)

#cmd_vel_pub = rospy.Publisher('/mul_vel_safe', Twist, queue_size = 1)	
cmd_vel_pub = rospy.Publisher('/tos_cmd_vel', Twist, queue_size = 1)	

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

back = Twist()	#こうすることで，Twistのフィールドにアクセス可能
back.linear.x = -0.1	#green_lightのTwistでx方向に0.5 m/s
back.angular.z = 0.0

print("wait_pose")

rospy.wait_for_message("/pose_6d", PoseWithCovarianceStamped)
print("ok")

print("wait_image")


#######################################################################################
#rospy.wait_for_message(*(image_topic[:2]))

#print(type(image_np))

#print(image_np.shape)
#########################################################################################

print("ok")

#<class 'numpy.ndarray'>
#(1080, 1920, 3)

print("wait_map")
rospy.wait_for_message("/map", OccupancyGrid)

print(type(grid))
print((width, height, resolution, x0, y0))
#print(grid.shape)    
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
    print("start call_openai_image")
    try:
        res = openai.chat.completions.create(
        model="gpt-4o",
        messages = [
            {"role": "system", "content": "あなたは画像解析AIです。"},
            {"role": "user", "content": [
                {"type": "text", "text": prompt}, 
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image}"}}

# {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}

            ]}
        ],
                temperature=0.0,timeout=60.0
                )

        return res.choices[0].message.content.splitlines()
    except openai.RateLimitError as e:
        print(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
        logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_image(image,prompt)  # 再試行
    except openai.OpenAIError as e:
        print(f"An error occurred: {e}")
        logging.error(f"An error occurred: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_image(image,prompt)  # 再試行
    except Exception as e:
        print(f"Unexpected error: {e}")
        logging.error(f"Unexpected error: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_image(image,prompt)  # 再試行

def call_openai_str(prompt):
    print("start call_openai_str")
    try:
        res = openai.chat.completions.create(
        model="gpt-4o",
        messages = [
            {"role": "system", "content": "あなたは文章理解AIです。"},
            {"role": "user", "content": [ {"type": "text", "text": prompt}]}
        ],
        temperature=0.0
        )

        return res.choices[0].message.content.splitlines()
    except openai.RateLimitError as e:
        print(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
        logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_str(prompt)  # 再試行
    except openai.OpenAIError as e:
        print(f"An error occurred: {e}")
        logging.error(f"An error occurred: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_str(prompt)  # 再試行
    except Exception as e:
        print(f"Unexpected error: {e}")
        logging.error(f"Unexpected error: {e}")
        time.sleep(60)  # 60秒待機してから再試行
        return call_openai_str(prompt)  # 再試行

def path1(image,direction):


    print("do_path1")
    if direction=="no":
        prompt="通路は画像のどの方向へ続いていますか。正面、やや左、やや右、真左、真右のどれですか。"
    elif direction=="left":
        prompt="左の通路は画像のどの方向へ続いていますか。正面、やや左、やや右、真左、真右のどれですか。"
    elif direction=="right":
        prompt="右の通路は画像のどの方向へ続いていますか。正面、やや左、やや右、真左、真右のどれですか。"
    elif direction=="straight":
        prompt="真ん中の通路は画像のどの方向へ続いていますか。正面、やや左、やや右、真左、真右のどれですか。"
    else:
        print("direction erra")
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
        print(res)
        print("path1 valueerror retry")
        return path1(image)

def path2(image):
    print("do_path2")
    prompt="あなたはロボットの遠隔操作AIです。ロボットの前方を撮ったカメラの画像をもとに、ロボットを通路に沿って移動させてください。ロボットが実行できるコマンドは「直進」、「左に緩やかに向きを変える」、「右に緩やかに向きを変える」、「行き止まりや曲がり角で左に向きを変える」、「行き止まりや曲がり角で左に向きを変える」の5つで、ロボットはそれぞれのコマンドに従って1m程度進みます。今回の画像に対してどのようなコマンドを出しますか？"
    res=call_openai_image(image,prompt)[0]
    print(res)

    prompt="以下の二重鍵括弧内の文に「直進」、「左に緩やかに向きを変える」、「右に緩やかに向きを変える」、「行き止まりや曲がり角で左に向きを変える」、「行き止まりや曲がり角で左に向きを変える」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「直進」の場合は1、「左に緩やかに向きを変える」の場合は2、「右に緩やかに向きを変える」の場合は3、「行き止まりや曲がり角で左に向きを変える」の場合は4、「行き止まりや曲がり角で右に向きを変える」の場合は5を出力してください。「「"+res+"」」"
    res=call_openai_str(prompt)
    try:
        output=int(res[0])
        print(output)
        return output
    except ValueError:
        print("path2 value erra")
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
    print("now")
    print(x,y,z)
    rospy.sleep(1.0)

def input_wait_key(comment):
    print(comment + "--enterで1秒後に開始", end="", flush=True)

    while not rospy.is_shutdown():
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            key_input = sys.stdin.readline().strip()
            rospy.loginfo(f"キー入力検出: {key_input}")
            break
    print("now")
    print(x,y,z)
    rospy.sleep(1.0)
    return key_input

def move(to):
    global move_check
    move_check=0
    input_wait(str(to)+"--enterで移動停止")

    rospy.wait_for_message("/pose_6d", PoseWithCovarianceStamped)

    x_to,y_to,z_to=target_point_on_circle(x, y, z, to, radius=1.0)

    xn=x
    yn=y
    zn=z

    msg= " ".join(["DRIVETOPOINT",str(int(x_to)),str(int(y_to)),str(int(z_to))])

    print(x,y,z)
    print(msg)


    tos_msg_pub.publish(msg)


    print("start10s")
    count=0
    while not rospy.is_shutdown():
        if count==50:
            break
        else:
            if caution.data: #障害物有
                print("障害物あるので停止")
                cmd_vel_pub.publish(stop)
                move_check=1
                break
        rospy.sleep(0.1)
        count=count+1
    print(count)

def move_position(x_to,y_to,z_to):

    input_wait(str("指定場所へ移動")+"--enterで移動停止")
    msg= " ".join(["DRIVETOPOINT",str(int(x_to*1000)),str(int(y_to*1000)),str(int(math.degrees(z_to)))])

    print(x,y,z)
    print(msg)


    tos_msg_pub.publish(msg)


    print("start10s")
    count=0
    while not rospy.is_shutdown():
        if count==50:
            break
        else:
            if caution.data: #障害物有
                print("障害物あるので停止")
                cmd_vel_pub.publish(stop)
                move_check=1
                break
        rospy.sleep(0.1)
        count=count+1
    print(count)

def move_back(to=back):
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
        cmd_vel_pub.publish(to)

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

def move_coution(direction="no"):

###########################################################################
    #   movenum=call_openai_api(encode_image(image_before))
    movenum=path1(encoded,direction)
    setnum=movenum
###################################################################



    movelist=[0,0,0,0,0,0,0]
    rospy.wait_for_message("/pose_6d", PoseWithCovarianceStamped)
    nowpositon=[x,y,z]
    print("nowposition")
    print(nowpositon)
    record.append([(x,y,z),0,image_before])
    flag=0
    move_check=0
    while True:
        if movenum==0:
            #record.append([(x,y,z),0,image_before])
            print("どの通路も認識できなかった")
            movelist[0]=1

        elif movenum==1:
            #record.append([(x,y,z),1,image_before])
            print("直進")
            move(0)
            movelist[1]=1
        
        elif movenum==2:
            #record.append([(x,y,z),2,image_before])
            print("左前")
            move(0.2618)
            #0.2618
            #15
            movelist[2]=1

        elif movenum==3:
            #record.append([(x,y,z),3,image_before])
            print("右前")
            move(-0.2618)
            #-15
            movelist[3]=1

        elif movenum==4:
            print("左回転")
            #record.append([(x,y,z),4,image_before])
            move(0.5236)
            #0.5236
            #30
            movelist[4]=1

        elif movenum==5:
            print("右回転")
            #record.append([(x,y,z),5,image_before])
            move(-0.5236)
            #-30
            movelist[5]=1

        else:
            #record.append([(x,y,z),6,image_before])
            print(movenum)
            movelist[6]=1

        


        input_wait("障害物チェック、次の認識へ")

        print("障害物チェック")
        print(move_check,caution)
        
        if move_check==1 or caution.data: #障害物有
            print("障害物あるので戻る")

            if movelist[1]==0:
                movenum=1
            elif movelist[2]==0:
                movenum=2
            elif movelist[3]==0:
                movenum=3
            elif movelist[4]==0:
                movenum=4
            elif movelist[5]==0:
                movenum=5
            else:
                if flag==0:
                    flag=1
                else:
                    flag=2

                

            move_back()
            #input_wait("戻る")

            msg= " ".join(["DRIVETOPOINT",str(int(nowpositon[0]*1000)),str(int(nowpositon[1]*1000)),str(int(math.degrees(nowpositon[2])))])
            print(x,y,z)
            print(msg)
            tos_msg_pub.publish(msg)

            input_wait("元の位置へ戻った")

            if flag==1:
                x_to,y_to,z_to=target_point_on_circle(nowpositon[0], nowpositon[1], nowpositon[2], math.pi/2, radius=2.0)

                msg= " ".join(["DRIVETOPOINT",str(int(x_to)),str(int(y_to)),str(int(math.degrees(nowpositon[2])))])

                print(x,y,z)
                print(msg)


                tos_msg_pub.publish(msg)

                input_wait("左へ移動した")


                if caution==False: #障害物無し
                    movelist=[0,0,0,0,0,0,0]
                    movenum=setnum
                else:
                    move_back()
                    x_to,y_to,z_to=target_point_on_circle(nowpositon[0], nowpositon[1], nowpositon[2], -math.pi/2, radius=2.0)

                    msg= " ".join(["DRIVETOPOINT",str(int(x_to)),str(int(y_to)),str(int(math.degrees(nowpositon[2])))])

                    print(x,y,z)
                    print(msg)


                    tos_msg_pub.publish(msg)  
                    input_wait("右へ移動した")
            elif flag==2:
                x_to,y_to,z_to=target_point_on_circle(nowpositon[0], nowpositon[1], nowpositon[2], -math.pi/2, radius=2.0)

                msg= " ".join(["DRIVETOPOINT",str(int(x_to)),str(int(y_to)),str(int(math.degrees(nowpositon[2])))])

                print(x,y,z)
                print(msg)


                tos_msg_pub.publish(msg)  
                input_wait("右へ移動した")
                
                movelist=[0,0,0,0,0,0,0]
                movenum=setnum                  

        else:
            print("障害物なしok")
            break



#地図と画像と位置が受け取れてる


####################################################################################################################################################


#cmd_vel_pub.publish(stop)


#graph = {
#'A': ['B', 'C'],
#'B': ['D', 'E'],
#'C': ['F'],
#'D': [],
#'E': ['F'],
#'F': []
#}
graph=[(0,2,[],[])]#(分岐点のノードnum、分岐数、各分岐先のノードnum,方向リスト)
before_node=0
set_angle=0

move_reco=[]
move_reco_num=0

now = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"move_path_tosm_array_{now}"
print(filename)
def make_point(before_num):
    global move_reco, move_reco_num
    move_reco.append([move_reco_num,(x,y,z),before_num])
    print("append")
    print([move_reco_num,(x,y,z)])
    move_reco_num=move_reco_num+1

before_num=None

try:
    while not rospy.is_shutdown():#koko
        print("start")
        input_wait("ループ開始")
        #cmd_vel_pub.publish(stop)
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

        print(len(image_np))
        #rospy.wait_for_message(*(image_topic[:2]))
        image_before=copy.deepcopy(image_np)
        print("image_ok")

        print(len(image_before))

        # 画像を表示
        cv2.namedWindow('Image', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Image', 800, 600)
        cv2.moveWindow('Image', 100, 100)

        cv2.imshow('Image', image_before)

        # キー入力待ち
        cv2.waitKey(0)

        # ウィンドウを閉じる
        cv2.destroyAllWindows()

        encoded=encode_image(image_before)

#以下画像認識
        path=call_openai_image_branches(encoded)
        #path=["straight","left","right"] or path=["dead_end"]
        print(path)

        make_point(before_num)

        key=input_wait_key("行き止まりなら0")
        if key=="0":
            path=["dead_end"]
            print("行き止まりとする")




        if path == ["dead_end"]:#行き止まり
            print("行き止まり")
#graph.append((move_reco[-1][0],分岐数,[],path))
#(分岐点のノードnum、分岐数、各分岐先のノードnum,分岐リスト)
#move_reco.append([move_reco_num,(x,y,z)])

            cou=0
            for i in graph:
                if len(i[2])!=i[1]:
                    back_node=cou
                cou=cou+1
            cou=0
            for i in graph:
                if i[0]==before_node:
                    before_ind=cou
                cou=cou+1
            graph[before_ind][2].append(move_reco[-1][0])
            graph.append((move_reco[-1][0],0,[],[]))

            target_point=graph[back_node][0]

            back_count=-1
            count=0
            for i in move_reco:
                if i[0]==move_reco[back_count][-1]:
                    back_count=count
                    break
                count=count+1

            while True:
            

                
                
                move_position(move_reco[back_count][1][0],move_reco[back_count][1][1],move_reco[back_count][1][0]+math.pi)
                input_wait("移動終了した")
                c=0
                for i in graph:
                    if i[0]==move_reco[back_count][0]:
                        back_pass_node=c
                    c=c+1


                if target_point== move_reco[back_count][0]:
                    back_flag=3
                    print("帰還した")
                    #帰還した
                    break

                print("image_wait")
        #        while image_flag==0:
        #            if (image_before!=image_np).any:
        #                image_before=copy.deepcopy(image_np)
        #                image_flag=1
        #            print("まだ")
        #            rospy.sleep(1.0)

                print(len(image_np))
                #rospy.wait_for_message(*(image_topic[:2]))
                image_before=copy.deepcopy(image_np)
                print("image_ok")

                print(len(image_before))

                # 画像を表示
                cv2.namedWindow('Image', cv2.WINDOW_NORMAL)
                cv2.resizeWindow('Image', 800, 600)
                cv2.moveWindow('Image', 100, 100)

                cv2.imshow('Image', image_before)

                # キー入力待ち
                cv2.waitKey(0)

                # ウィンドウを閉じる
                cv2.destroyAllWindows()

                encoded=encode_image(image_before)

        #以下画像認識
                path=call_openai_image_branches(encoded)
                #path=["straight","left","right"] or path=["dead_end"]
                print(path)

                if path != ["dead_end"] and len(path)!=1:#
                    print("新しい分岐かも")
                    branch_check=[move_reco[back_count][0]]
                    before_back_count=back_count
                    count=0
                    for i in move_reco:
                        if i[0]==move_reco[back_count][-1]:
                            back_count=count
                            break
                        count=count+1
                    
                    while True:
                       

                      

                        move_position(move_reco[back_count][1][0],move_reco[back_count][1][1],move_reco[back_count][1][0]+math.pi)

                        c=0
                        for i in graph:
                            if i[0]==move_reco[back_count][0]:
                                back_pass_node=c
                            c=c+1
                        

                        if target_point== move_reco[back_count][0]:
                            print("帰還した")
                            back_flag=0
                            break

                        print("image_wait")
                #        while image_flag==0:
                #            if (image_before!=image_np).any:
                #                image_before=copy.deepcopy(image_np)
                #                image_flag=1
                #            print("まだ")
                #            rospy.sleep(1.0)

                        print(len(image_np))
                        #rospy.wait_for_message(*(image_topic[:2]))
                        image_before=copy.deepcopy(image_np)
                        print("image_ok")

                        print(len(image_before))

                        # 画像を表示
                        cv2.namedWindow('Image', cv2.WINDOW_NORMAL)
                        cv2.resizeWindow('Image', 800, 600)
                        cv2.moveWindow('Image', 100, 100)

                        cv2.imshow('Image', image_before)

                        # キー入力待ち
                        cv2.waitKey(0)

                        # ウィンドウを閉じる
                        cv2.destroyAllWindows()

                        encoded=encode_image(image_before)

                #以下画像認識
                        path=call_openai_image_branches(encoded)
                        #path=["straight","left","right"] or path=["dead_end"]
                        print(path)

                        if len(path)==1:#新しい分岐
                            print("分岐終了")
                            exist=0
                            for i in branch_check:
                                for j in graph:
                                    if j[0]==i:
                                        exist=1
                            
                            if exist==0:#
                                print("new分岐")
                                back_flag=1
                                break
                            else:
                                #
                                print("既に存在している分岐だった")
                                back_flag=2
                                break
                        branch_check.append(move_reco[back_count][0])
                        before_back_count=back_count
                        count=0
                        for i in move_reco:
                            if i[0]==move_reco[back_count][-1]:
                                back_count=count
                                break
                            count=count+1
                   
                    #move_reco[-(1+back_count)][0]にいる  最後の分岐点は  move_reco[-back_count][0]
                    if back_flag==0:#帰還した
                        move_position(move_reco[back_count][1][0],move_reco[back_count][1][1],move_reco[back_count][1][0])
                        #後ろ向いて、分岐ミエンくなるまで未達成方向へ
                        before_node=move_reco[back_count][0]

                        #graph.append((move_reco[-1][0],分岐数,[],path))
#(分岐点のノードnum、分岐数、各分岐先のノードnum,分岐リスト)
                        direction_yet=path[len(graph[back_node][2])]
#graph[before_node][2].append(move_reco[-1][0])

                        while True:
                                print("分岐内移動")
                                move_coution(direction_yet)
                                before_num=target_point
                            
                                print("image_wait")
                        #        while image_flag==0:
                        #            if (image_before!=image_np).any:
                        #                image_before=copy.deepcopy(image_np)
                        #                image_flag=1
                        #            print("まだ")
                        #            rospy.sleep(1.0)

                                print(len(image_np))
                                #rospy.wait_for_message(*(image_topic[:2]))
                                image_before=copy.deepcopy(image_np)
                                print("image_ok")

                                print(len(image_before))

                                # 画像を表示
                                cv2.namedWindow('Image', cv2.WINDOW_NORMAL)
                                cv2.resizeWindow('Image', 800, 600)
                                cv2.moveWindow('Image', 100, 100)

                                cv2.imshow('Image', image_before)

                                # キー入力待ち
                                cv2.waitKey(0)

                                # ウィンドウを閉じる
                                cv2.destroyAllWindows()

                                encoded=encode_image(image_before)

                        #以下画像認識
                                path=call_openai_image_branches(encoded)
                                #path=["straight","left","right"] or path=["dead_end"]
                                print(path)

                                if len(path)==1:#
                                    print("分岐終了")
                                    #move_reco.append([move_reco_num,(x,y,z)])
#                                    cou=0
#                                    for i in graph:
#                                        if len(i[2])!=i[1]:
#                                            before_node=cou
#                                        cou=cou+1
#                                    graph[before_node][2].append(move_reco[-1][0])
#                                    graph.append((move_reco[-1][0],dirction_count,[],path))
#                                    #graph.append((move_reco[-1][0],分岐数,[],path))
#                                    #(分岐点のノードnum、分岐数、各分岐先のノードnum,分岐リスト)
                                    
                                    break
                                make_point(before_num)


                        break
                    elif back_flag==1:#
                        print("既存じゃない")

                        #back_pass_node  既に通り過ぎたまたは今いるノードの添え字
                        #back_nopass_node  次にと通るはずのノード添え字
                        #一つ戻って、分岐ミエンくなるまで未達成方向へ　分岐の追加
                        move_position(move_reco[before_back_count][1][0],move_reco[before_back_count][1][1],move_reco[before_back_count][1][0]+math.pi)

                        before_num=move_reco[before_back_count][0]
                        c=0
                        for i in graph:
                            for j in i[2]:
                                if graph[c][0]==j:
                                    back_nopass_node=c
                            c=c+1

                        c=0
                        for i in graph[back_nopass_node][2]:
                            if i == graph[back_pass_node][0]:
                                graph[back_nopass_node][2][c]=move_reco[before_back_count][0]
                        
 


                        print("image_wait")
                        #        while image_flag==0:
                        #            if (image_before!=image_np).any:
                        #                image_before=copy.deepcopy(image_np)
                        #                image_flag=1
                        #            print("まだ")
                        #            rospy.sleep(1.0)

                        print(len(image_np))
                        #rospy.wait_for_message(*(image_topic[:2]))
                        image_before=copy.deepcopy(image_np)
                        print("image_ok")

                        print(len(image_before))

                        # 画像を表示
                        cv2.namedWindow('Image', cv2.WINDOW_NORMAL)
                        cv2.resizeWindow('Image', 800, 600)
                        cv2.moveWindow('Image', 100, 100)

                        cv2.imshow('Image', image_before)

                        # キー入力待ち
                        cv2.waitKey(0)

                        # ウィンドウを閉じる
                        cv2.destroyAllWindows()

                        encoded=encode_image(image_before)

                        #以下画像認識
                        path=call_openai_image_branches(encoded)
                        #path=["straight","left","right"] or path=["dead_end"]
                        print(path)


                        graph.append((move_reco[before_back_count][0],len(path),[back_pass_node],path))

                        before_node=move_reco[before_back_count][0]

                        if "left" in path:
                            direction="left"
                        else:
                            direction="right"

                        while True:
                            print(direction)
                            move_coution(direction)
                            before_num=move_reco_num-1

                            print("image_wait")
                        #        while image_flag==0:
                        #            if (image_before!=image_np).any:
                        #                image_before=copy.deepcopy(image_np)
                        #                image_flag=1
                        #            print("まだ")
                        #            rospy.sleep(1.0)

                            print(len(image_np))
                            #rospy.wait_for_message(*(image_topic[:2]))
                            image_before=copy.deepcopy(image_np)
                            print("image_ok")

                            print(len(image_before))

                            # 画像を表示
                            cv2.namedWindow('Image', cv2.WINDOW_NORMAL)
                            cv2.resizeWindow('Image', 800, 600)
                            cv2.moveWindow('Image', 100, 100)

                            cv2.imshow('Image', image_before)

                            # キー入力待ち
                            cv2.waitKey(0)

                            # ウィンドウを閉じる
                            cv2.destroyAllWindows()

                            encoded=encode_image(image_before)

                        #以下画像認識
                            path=call_openai_image_branches(encoded)
                            #path=["straight","left","right"] or path=["dead_end"]
                            print(path)

                            if len(path)==1:#
                                print("分岐終了")

                                break
                            make_point(before_num)



                        break
                    
                else:
                    count=0
                    for i in move_reco:
                        if i[0]==move_reco[back_count][-1]:
                            back_count=count
                            break
                        count=count+1
            #kikannsitarakoko


            if back_flag==3:#帰還した
                move_position(move_reco[back_count][1][0],move_reco[back_count][1][1],move_reco[back_count][1][0])
                #後ろ向いて、分岐ミエンくなるまで未達成方向へ
                before_node=move_reco[back_count][0]

                #graph.append((move_reco[-1][0],分岐数,[],path))
#(分岐点のノードnum、分岐数、各分岐先のノードnum,分岐リスト)
                direction_yet=path[len(graph[back_node][2])]
#graph[before_node][2].append(move_reco[-1][0])

                while True:
                        print(direction)
                        move_coution(direction_yet)
                        before_num=target_point
                    
                        print("image_wait")
                #        while image_flag==0:
                #            if (image_before!=image_np).any:
                #                image_before=copy.deepcopy(image_np)
                #                image_flag=1
                #            print("まだ")
                #            rospy.sleep(1.0)

                        print(len(image_np))
                        #rospy.wait_for_message(*(image_topic[:2]))
                        image_before=copy.deepcopy(image_np)
                        print("image_ok")

                        print(len(image_before))

                        # 画像を表示
                        cv2.namedWindow('Image', cv2.WINDOW_NORMAL)
                        cv2.resizeWindow('Image', 800, 600)
                        cv2.moveWindow('Image', 100, 100)

                        cv2.imshow('Image', image_before)

                        # キー入力待ち
                        cv2.waitKey(0)

                        # ウィンドウを閉じる
                        cv2.destroyAllWindows()

                        encoded=encode_image(image_before)

                #以下画像認識
                        path=call_openai_image_branches(encoded)
                        #path=["straight","left","right"] or path=["dead_end"]
                        print(path)

                        if len(path)==1:#分岐終了
                            print("分岐終了")
                            #move_reco.append([move_reco_num,(x,y,z)])
#                                    cou=0
#                                    for i in graph:
#                                        if len(i[2])!=i[1]:
#                                            before_node=cou
#                                        cou=cou+1
#                                    graph[before_node][2].append(move_reco[-1][0])
#                                    graph.append((move_reco[-1][0],dirction_count,[],path))
#                                    #graph.append((move_reco[-1][0],分岐数,[],path))
#                                    #(分岐点のノードnum、分岐数、各分岐先のノードnum,分岐リスト)
                            
                            break
                        make_point(before_num)



        else:
            dirction_count=len(path)
            if dirction_count==1:#
                print("通路")
                move_coution()
                before_num=move_reco_num-1
            else:# 分岐
                print("分岐")
                #if "left" in path:
                #    direction="left"
                #else:
                #    direction="straight"
                direction="left"
                while True:
                    print(direction)
                    move_coution(direction)
                    before_num=move_reco_num-1
                
                    print("image_wait")
            #        while image_flag==0:
            #            if (image_before!=image_np).any:
            #                image_before=copy.deepcopy(image_np)
            #                image_flag=1
            #            print("まだ")
            #            rospy.sleep(1.0)

                    print(len(image_np))
                    #rospy.wait_for_message(*(image_topic[:2]))
                    image_before=copy.deepcopy(image_np)
                    print("image_ok")

                    print(len(image_before))

                    # 画像を表示
                    cv2.namedWindow('Image', cv2.WINDOW_NORMAL)
                    cv2.resizeWindow('Image', 800, 600)
                    cv2.moveWindow('Image', 100, 100)

                    cv2.imshow('Image', image_before)

                    # キー入力待ち
                    cv2.waitKey(0)

                    # ウィンドウを閉じる
                    cv2.destroyAllWindows()

                    encoded=encode_image(image_before)

            #以下画像認識
                    path=call_openai_image_branches(encoded)
                    #path=["straight","left","right"] or path=["dead_end"]
                    print(path)

                    if len(path)==1:#分岐終了
                        print("分岐終了")
                                    #move_reco.append([move_reco_num,(x,y,z)])
                        cou=0
                        for i in graph:
                            if i[0]==before_node:
                                before_ind=cou
                            cou=cou+1
                        graph[before_ind][2].append(move_reco[-1][0])
                        #graph[before_node][2].append(move_reco[-1][0])
                        graph.append((move_reco[-1][0],dirction_count,[],path))
                        before_node=move_reco[-1][0]
                        #graph.append((move_reco[-1][0],分岐数,[],path))
                        #(分岐点のノードnum、分岐数、各分岐先のノードnum,分岐リスト)
                        break
                    make_point(before_num)
                    






     #   move_coution()
#move_caution　ここから

############################################################################
#     #   movenum=call_openai_api(encode_image(image_before))
#        movenum=path1(encoded)
#        setnum=movenum
####################################################################
#
#
#
#        movelist=[0,0,0,0,0,0,0]
#        rospy.wait_for_message("/pose_6d", PoseWithCovarianceStamped)
#        nowpositon=[x,y,z]
#        print("nowposition")
#        print(nowpositon)
#        record.append([(x,y,z),0,image_before])
#        flag=0
#        move_check=0
#        while True:
#            if movenum==0:
#                #record.append([(x,y,z),0,image_before])
#                print("どの通路も認識できなかった")
#                movelist[0]=1
#
#            elif movenum==1:
#                #record.append([(x,y,z),1,image_before])
#                print("直進")
#                move(0)
#                movelist[1]=1
#            
#            elif movenum==2:
#                #record.append([(x,y,z),2,image_before])
#                print("左前")
#                move(0.2618)
#                #0.2618
#                #15
#                movelist[2]=1
#
#            elif movenum==3:
#                #record.append([(x,y,z),3,image_before])
#                print("右前")
#                move(-0.2618)
#                #-15
#                movelist[3]=1
#
#            elif movenum==4:
#                print("左回転")
#                #record.append([(x,y,z),4,image_before])
#                move(0.5236)
#                #0.5236
#                #30
#                movelist[4]=1
#
#            elif movenum==5:
#                print("右回転")
#                #record.append([(x,y,z),5,image_before])
#                move(-0.5236)
#                #-30
#                movelist[5]=1
#
#            else:
#                #record.append([(x,y,z),6,image_before])
#                print(movenum)
#                movelist[6]=1
#
#            
#
#
#            input_wait("障害物チェック、次の認識へ")
#
#            print("障害物チェック")
#            print(move_check,caution)
#            
#            if move_check==1 or caution.data: #障害物有
#                print("障害物あるので戻る")
#
#                if movelist[1]==0:
#                    movenum=1
#                elif movelist[2]==0:
#                    movenum=2
#                elif movelist[3]==0:
#                    movenum=3
#                elif movelist[4]==0:
#                    movenum=4
#                elif movelist[5]==0:
#                    movenum=5
#                else:
#                    if flag==0:
#                        flag=1
#                    else:
#                        flag=2
#
#                    
#
#                #move_back()
#                input_wait("戻る")
#
#                msg= " ".join(["DRIVETOPOINT",str(int(nowpositon[0]*1000)),str(int(nowpositon[1]*1000)),str(int(math.degrees(nowpositon[2])))])
#                print(x,y,z)
#                print(msg)
#                tos_msg_pub.publish(msg)
#
#                input_wait("元の位置へ戻った")
#
#                if flag==1:
#                    x_to,y_to,z_to=target_point_on_circle(nowpositon[0], nowpositon[1], nowpositon[2], math.pi/2, radius=2.0)
#
#                    msg= " ".join(["DRIVETOPOINT",str(int(x_to)),str(int(y_to)),str(int(math.degrees(nowpositon[2])))])
#
#                    print(x,y,z)
#                    print(msg)
#
#
#                    tos_msg_pub.publish(msg)
#
#                    input_wait("左へ移動した")
#
#
#                    if caution==False: #障害物無し
#                        movelist=[0,0,0,0,0,0,0]
#                        movenum=setnum
#                    else:
#                        move_back()
#                        x_to,y_to,z_to=target_point_on_circle(nowpositon[0], nowpositon[1], nowpositon[2], -math.pi/2, radius=2.0)
#
#                        msg= " ".join(["DRIVETOPOINT",str(int(x_to)),str(int(y_to)),str(int(math.degrees(nowpositon[2])))])
#
#                        print(x,y,z)
#                        print(msg)
#
#
#                        tos_msg_pub.publish(msg)  
#                        input_wait("右へ移動した")
#                elif flag==2:
#                    x_to,y_to,z_to=target_point_on_circle(nowpositon[0], nowpositon[1], nowpositon[2], -math.pi/2, radius=2.0)
#
#                    msg= " ".join(["DRIVETOPOINT",str(int(x_to)),str(int(y_to)),str(int(math.degrees(nowpositon[2])))])
#
#                    print(x,y,z)
#                    print(msg)
#
#
#                    tos_msg_pub.publish(msg)  
#                    input_wait("右へ移動した")
#                    
#                    movelist=[0,0,0,0,0,0,0]
#                    movenum=setnum                  
#
#            else:
#                print("障害物なしok")
#                break
#
#move_caution　ここまで

    print("\nプログラムが中断されました。後処理を実行します。")


# 配列の作成
    array_r = np.array(record, dtype=object)
    array_m = np.array(move_reco, dtype=object)
    array_g = np.array(graph, dtype=object)



# 配列を保存
    np.save(filename+"r.npy", array_r)
    np.save(filename+"m.npy", array_m)
    np.save(filename+"g.npy", array_g)
    print(filename)

except KeyboardInterrupt:
    print("\nプログラムが中断されました。後処理を実行します。")

# 配列の作成
    array_r = np.array(record, dtype=object)
    array_m = np.array(move_reco, dtype=object)
    array_g = np.array(graph, dtype=object)

# 配列を保存
    np.save(filename+"r.npy", array_r)
    np.save(filename+"m.npy", array_m)
    np.save(filename+"g.npy", array_g)
    print(filename)






        




#kouhannbubunn

#kekkahasayasinnrei

#ranndoma-kunosetumeimo



移動検知でなんかとまらん
行き止まりの時ちょっと左右見る


  File "/home/robovie/catkin_ws/src/ros_class_yoshizawa/src/move_around_tosm.py", line 1278, in <module>
    direction_yet=path[len(graph[back_node][2])]
IndexError: list index out of range