#!/usr/bin/env python

import rosbag
import rospy
import numpy as np
import matplotlib.pyplot as plt
from cv_bridge import CvBridge
import sys
import os
import cv2
import math
import networkx as nx


#
#cd ./catkin_ws/src/ros_class_yoshizawa/src
#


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

print(nodelist)

count=0
for i in nodelist:
    count=count+len(i[2])

print(count)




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

    
#print(G)
print(G.edges)
#print(G.nodes)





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
            closest_edge = (u, v)
            ration=t_clamped

    direction=(p[2]-graph.edges[closest_edge[0],closest_edge[1]]["theta"])%(2*math.pi)
    if 3*math.pi/2>direction>math.pi/2:
        closest_edge = (closest_edge[1], closest_edge[0])
        direction=direction-math.pi
        ration=1-ration
    else:
        if direction>math.pi:
            direction=direction-2*math.pi


    return closest_edge, direction, ration


def point_to_segment_distance(p, a, b):
    """
    p: 対象の点 (x, y)
    a, b: 線分の端点 (x, y)
    return: 距離, 最近接点の座標
    """
    p = np.array(p)
    a = np.array(a)
    b = np.array(b)
    ab = b - a
    ap = p - a

    # ab方向への射影係数 t（線分a-b上のどこに最近接点があるか）
    t = np.dot(ap, ab) / np.dot(ab, ab)
    t_clamped = np.clip(t, 0, 1)  # 線分の外に出ないよう制限

    # 最近接点
    closest = a + t_clamped * ab
    distance = np.linalg.norm(p - closest)
    return distance, tuple(closest)

print(G.nodes[1])
print(G.edges[1,14])
print(G.edges[14,1])

# --- 例 ---
#A = (0, 0)
#B = (4, 4)
#P = (2, 0)

#d = point_line_distance(*A, *B, *P)
#print(f"距離 = {d:.3f}")




min_dist = float('inf')
closest_edge = None

for u, v in G.edges():
    a = G.nodes[u]['coordinate']
    b = G.nodes[v]['coordinate']
    d, _ = point_to_segment_distance((33.20551603785894*1000,-2.424099105178994*1000), a, b)
    if d < min_dist:
        min_dist = d
        closest_edge = (u, v)


#print(closest_edge)



min_dist = float('inf')
closest_edge = None

for u, v in G.edges():
    a = G.nodes[u]['coordinate']
    b = G.nodes[v]['coordinate']
    d, _ = point_to_segment_distance((9.587398932127211*1000,4.478491787322395*1000), a, b)
    if d < min_dist:
        min_dist = d
        closest_edge = (u, v)


#print(closest_edge)



min_dist = float('inf')
closest_edge = None

for u, v in G.edges():
    a = G.nodes[u]['coordinate']
    b = G.nodes[v]['coordinate']
    d, _ = point_to_segment_distance((30.209126573959797*1000,-2.8856899363691424*1000), a, b)
    if d < min_dist:
        min_dist = d
        closest_edge = (u, v)


#print(closest_edge)



print(newpoint_to_segment_distance([33.20551603785894, -2.424099105178994, -2.6777997559329982], G))  #0
print(newpoint_to_segment_distance([9.587398932127211,4.478491787322395,1.9557684494817962], G))    #38
print(newpoint_to_segment_distance([24.658116319312377,-5.804309228795816,2.5984753473659468], G))  #30
print(newpoint_to_segment_distance([24.658116319312377,-5.804309228795816,-0.6], G))  #30向き逆