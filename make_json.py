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





####################################################################################################################################
#map
####################################################################################################################################
#0_H_2_0_x_x_x_x 4040 309 1_p 18_p
#[0, [4040, 309], [[1, 'p'], [18, 'p']]]ノード番号、座標、接続先リスト

# e1_t e2_t..enum_t: ノード接続情報の読み取り 『e』 は接続先エッジ番号 『_』 は接続先、『c』 はエッジ分類を示す: 
# 『e』->廊下の終端, 『p』->通路, 『i』-> 建物への入線エッジ, 『o』 -> 建物からの出線エッジ, 『u』 -> 階段上行, 『d』 -> 階段下行
# e1_l e2_l..enum_l: ランドマーク情報の読み取り 「e_L」 『e』 はランドマークが存在する辺番号、『L』 はランドマーク名


# .datファイルから読み込む
with open("./atcOsHallway_route.dat", "r", encoding="utf-8") as file:
    lines = file.readlines()  # ファイルの全行をリストとして取得

# 読み込んだデータを表示
#for line in enumerate(lines):
    #print(f"Line {i}: {line.strip()}")  # 改行を削除して表示

lines = [x.replace("\n","").split() for x in lines if not (x.lstrip().startswith("#") or x=="\n")]
del lines[:2]

print(lines)
print(len(lines))

nodelist=[]
for i in lines:
    nodelist.append([int(i[0].split("_")[0]),[int(i[1]),int(i[2])],[[int(x.split("_")[0]),x.split("_")[1]] for x in i[3:]]])


def calculate_angle(x1, y1, x2, y2):
    # x1, y1, x2, y2: 2点の座標
    dy = y2 - y1
    dx = x2 - x1
    angle_rad = math.atan2(dy, dx)  # ラジアンで角度を取得
    return angle_rad  # 返すのはラジアンで、範囲は -π から π です


G = nx.DiGraph() #有向

#G = nx.Graph() #無向
for i in nodelist:
    G.add_node(i[0], coordinate=i[1])

for i in nodelist:
    for j in i[2]:
        #G.add_edge(i[0], j[0], theta=0)
        G.add_edge(i[0], j[0], theta=calculate_angle(G.nodes[i[0]]['coordinate'][0], G.nodes[i[0]]['coordinate'][1], G.nodes[j[0]]['coordinate'][0], G.nodes[j[0]]['coordinate'][1]))

def newpoint_to_segment_distance(p, graph):
    min_dist = float('inf')
    closest_edge = None
    ration=None
    for u, v in graph.edges():

        ab=[graph.nodes[v]['coordinate'][0]-graph.nodes[u]['coordinate'][0], graph.nodes[v]['coordinate'][1]-graph.nodes[u]['coordinate'][1]]
        ap=[p[0]*1000-graph.nodes[u]['coordinate'][0], p[1]*1000-graph.nodes[u]['coordinate'][1]]

        t = np.dot(ap, ab) / np.dot(ab, ab)
        t_clamped = np.clip(t, 0, 1)  # 線分の外に出ないよう制限

        diff=[None,None]
        for i in range(2):
            diff[i]=p[i]*1000-(graph.nodes[u]['coordinate'][i] + t_clamped * ab[i])


        distance = np.linalg.norm(diff)

        if distance < min_dist:
            min_dist = distance
            closest_edge = [u, v]
            ration=t_clamped

    direction=(p[2]-graph.edges[closest_edge[0],closest_edge[1]]["theta"])%(2*math.pi)
    if 3*math.pi/2>direction>math.pi/2:
        closest_edge = [closest_edge[1], closest_edge[0]]
        direction=direction-math.pi
        ration=1-ration
    else:
        if direction>math.pi:
            direction=direction-2*math.pi

    #番号aからb、向き、比率aが0、bが1
    return [closest_edge, direction, ration]
####################################################################################################################################



#使用するファイル名
bagname="2025-05-29-1"
#bagname="2025-05-27"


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

    if topic=="/pose_6d":
        dtime.append(t.secs+t.nsecs/1000000000)
        dlist.append([msg.pose.pose.position.x, msg.pose.pose.position.y, tf.transformations.euler_from_quaternion((msg.pose.pose.orientation.x, msg.pose.pose.orientation.y, msg.pose.pose.orientation.z, msg.pose.pose.orientation.w))[2]])


###ここから
#    if topic=="/videofile/image_raw/compressed":     #2025-05-27
#        tlist.append(t.secs+t.nsecs/1000000000)
        #print(i)
#        np_arr = np.fromstring(msg.data, np.uint8)
        #print(np_arr)
        #print(len(np_arr))
#        image_np = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
        #print(image_np)
###ここまで
    

###ここから
    if topic=="/usb_cam/image_raw":   #2025-05-29-2
        tlist.append(t.secs+t.nsecs/1000000000)
        bridge = CvBridge()
        image_np = bridge.imgmsg_to_cv2(msg, "bgr8")

###ここまで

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
 

print("start")



strjson="["


#通路の有無判断
list0=[]
list1=[]
list2=[]
listmiss=[]



for i in range(len(placelist)):





    if imglist[i] is None:
        print(i)
        print("nodate")

    else:
            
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



        res_inter = openai.chat.completions.create(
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
                            "画像内に分かれ道はありますか。ある場合は1をない場合は0を出力してください。これらの数字のみで返答をしてください。"
    #画像内に分かれ道はありますか。ある場合は1をない場合は0を、判断ができなかった場合は2を出力してください。これらの数字のみで返答をしてください。
                            )},
                        {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image0}"}},                   
                    ],
                },
        ],
        temperature=0.0
        )

        #print(res_inter.choices[0].message.content)

        #print(res.choices[0].message.content)








        outputlist=res.choices[0].message.content.splitlines()


        #ここ修正した　試してない
        outputlist_inter=res_inter.choices[0].message.content

        # 出力をJSONとして整形
        json_output =  "\n".join(outputlist[1:len(outputlist)-1])
        #json_output_inter =  "\n".join(outputlist_inter[1:len(outputlist_inter)-1])
        json_output_inter=outputlist_inter

        strjson=strjson+'{"番号":'+str(i)+',"内容":'+json_output+',"場所":'+str(placelist[i][0])+',"グラフ":'+str(newpoint_to_segment_distance(placelist[i][0], G))+',"分かれ道":"'+json_output_inter+'"},'
        
        #print(newpoint_to_segment_distance([24.658116319312377,-5.804309228795816,-0.6], G))  #30向き逆


        print(json_output)
        print(json_output_inter)
        print(i)




    #3をint型以外の結果とする
        try:
            number = int(json_output_inter)
        except ValueError as e:
            number = 3


        if number==0:
            list0.append(i)
        if number==1:
            list1.append(i)
        if number==2:
            list2.append(i)
        if number==3:
            listmiss.append(i)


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



print(list0)
print(list1)
print(list2)
print(listmiss)
























######################################################
