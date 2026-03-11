#!/usr/bin/env python

import rosbag
import rospy
import numpy as np
import matplotlib.pyplot as plt
from cv_bridge import CvBridge
import sys
import os
import cv2
import collections
from skimage.morphology import medial_axis
import networkx as nx
import copy

#
#        cd ./catkin_ws/src/ros_class_yoshizawa/src
#



#五つ目のグラフがボロノイ図



#args = sys.argv
#print(len(args))
#assert len(args)>=2, "you must specify the argument."


# get path
#filename=os.path.normpath(os.path.join(os.getcwd(),args[1]))
filename=os.path.normpath(os.path.join(os.getcwd(),"../bag/2025-05-29-2.bag"))



print(filename)

# read from bag file
bag = rosbag.Bag(filename)

i=0
for topic, msg, t in bag.read_messages():
#    if topic=="/videofile/image_raw/compressed":
#        print(i)
#        np_arr = np.fromstring(msg.data, np.uint8)
        #print(np_arr)
        #print(len(np_arr))
#        image_np = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
        #print(image_np)

    if topic=="/map":

        map=msg.data

        width=msg.info.width
        height=msg.info.height

        res=msg.info.resolution
        #m/cell

        x0=msg.info.origin.position.x
        y0=msg.info.origin.position.y
        #x0y0は地図のセル00の実際の場所(m)

        break

bag.close()


with open("../map.txt", mode='w') as f:
    f.write(str(map))



print(len(map),height,width)






grid=[]
for i in range(0,height):
    grid_w=[]
    for j in range(0,width):
        grid_w.append(map[i*height+j])    
    grid.append(grid_w)

grid=np.array(grid)

binary_map = np.where(grid == 100, 0.5, grid)  # 障害物
binary_map = np.where(grid == -1, 1, binary_map)
#binary_map[grid == -1] = 1               # 未知領域も障害物扱い



#a=plt.imshow(binary_map)
#plt.colorbar(a)
#plt.show()






imG=cv2.imread("./map.pgm",cv2.IMREAD_GRAYSCALE)
print(imG.shape)


#imC=collections.Counter(imG.tolist())


print(np.unique(imG))
print("[  0 205 254]OK!!")


#a=plt.imshow(imG)
#plt.colorbar(a)
#plt.show()



binary_map = np.where(imG >= 250, 255, 0)  # 障害物
#b=plt.imshow(binary_map)
#plt.colorbar(b)
#plt.show()

print(binary_map.dtype)
binary_map = binary_map.astype('uint8')
dist_transform = cv2.distanceTransform(binary_map, cv2.DIST_L2, 5)

#c=plt.imshow(dist_transform)
#plt.colorbar(c, cmap='hot')
#plt.show()

skeleton, dist_on_skel = medial_axis(binary_map != 0, return_distance=True)

#e=plt.imshow(skeleton)
#plt.colorbar(e)
#plt.show()

x=0
binary_map = np.where(binary_map == 255, 1, 0)
for i in range(0,height):
    for j in range(0,width):
        if skeleton[i][j]==True:
            binary_map[i][j]=2
            x=x+1


print(x)
d=plt.imshow(binary_map)
plt.colorbar(d)
plt.show()




#image = np.array([[0, 0, 0, 0, 0],
#                  [0, 1, 1, 1, 0],
#                  [0, 1, 0, 1, 0],
#                  [0, 1, 1, 1, 0],
#                  [0, 0, 0, 0, 0]], dtype=bool)

# メディアルアクシスを計算
#skeleton, distance = medial_axis(image, return_distance=True)

#print("Medial Axis:")
#print(skeleton)
#print("Distance Transform:")
#print(distance)











#ここからnew










# 8近傍方向
neighbors = [(-1,-1), (-1,0), (-1,1),
             (0,-1),         (0,1),
             (1,-1),  (1,0),  (1,1)]

# NetworkXグラフ
G = nx.Graph()

# 1. ノード候補の分類
for y, x in zip(*np.where(skeleton)):
    # 隣接する骨格ピクセル数
    deg = sum(skeleton[y+dy, x+dx] 
              for dy, dx in neighbors
              if 0 <= y+dy < skeleton.shape[0] and 0 <= x+dx < skeleton.shape[1])
    if deg != 2:  # 分岐 or 端点
        G.add_node((y, x), degree=deg)

num=0

# 2. ノード間のエッジ抽出
visited = set()
for node in G.nodes():
    for dy, dx in neighbors:
        path = []
        y, x = node
        ny, nx_ = y + dy, x + dx
        if not (0 <= ny < skeleton.shape[0] and 0 <= nx_ < skeleton.shape[1]):
            continue
        if skeleton[ny, nx_] and (ny, nx_) not in G.nodes():
            # 経路をたどって次のノードまで
            cy, cx = ny, nx_
            prev = node
            while True:
                path.append((cy, cx))
                # 次の候補
                next_pixels = [(cy+dy, cx+dx) for dy, dx in neighbors
                               if 0 <= cy+dy < skeleton.shape[0] and 0 <= cx+dx < skeleton.shape[1]
                               and skeleton[cy+dy, cx+dx]
                               and (cy+dy, cx+dx) != prev]
                if not next_pixels:
                    break
                cy, cx = next_pixels[0]
                prev = path[-1]
                if (cy, cx) in G.nodes():
                    if not G.has_edge(node, (cy,cx)):
                        G.add_edge(node, (cy, cx), path=path, number=num)
                        num=num+1
                    break

# 結果
#print("ノード:", G.nodes(data=True))
#print("エッジ:", G.edges(data=True))
print(len(G.edges(data=True)))
print(num)




#x=0
binary_mapG = copy.deepcopy(binary_map)
for i in G.nodes(data=True):
    binary_mapG[i[0][0]][i[0][1]]=5
for i in G.edges(data=True):
    k=0
    for j in i[2]["path"]:
        if 0 < k < len(i[2]["path"])-1:
            binary_mapG[j[0]][j[1]]=4 #edges   きみどり？
        
        k=k+1

    binary_mapG[i[0][0]][i[0][1]]=3  #きいろ?
    binary_mapG[i[1][0]][i[1][1]]=3

#            x=x+1

















#試しにノードがノードのみに隣接してる点を削除



print("G2")



# NetworkXグラフ
G2 = nx.Graph()

# 1. ノード候補の分類

count=0 

for i in G.nodes(data=True):
    if binary_mapG[i[0][0]][i[0][1]] != 5:
        
        G2.add_node((i[0][0],i[0][1]),degree=i[1]["degree"])
    else:
        count=count+1
        
print(count)


# 2. ノード間のエッジ抽出
visited = set()
for node in G2.nodes():
    for dy, dx in neighbors:
        path = []
        y, x = node
        ny, nx_ = y + dy, x + dx
        if not (0 <= ny < skeleton.shape[0] and 0 <= nx_ < skeleton.shape[1]):
            continue
        if skeleton[ny, nx_] and (ny, nx_) not in G2.nodes():
            # 経路をたどって次のノードまで
            cy, cx = ny, nx_
            prev = node
            while True:
                path.append((cy, cx))
                # 次の候補
                next_pixels = [(cy+dy, cx+dx) for dy, dx in neighbors
                               if 0 <= cy+dy < skeleton.shape[0] and 0 <= cx+dx < skeleton.shape[1]
                               and skeleton[cy+dy, cx+dx]
                               and (cy+dy, cx+dx) != prev]
                if not next_pixels:
                    break
                cy, cx = next_pixels[0]
                prev = path[-1]
                if (cy, cx) in G2.nodes():
                    G2.add_edge(node, (cy, cx), path=path)
                    break


#x=0
binary_mapG2 = copy.deepcopy(binary_map)
for i in G2.nodes(data=True):
    binary_mapG2[i[0][0]][i[0][1]]=5 #node
for i in G2.edges(data=True):
    k=0
    for j in i[2]["path"]:
        if 0 < k < len(i[2]["path"])-1:
            binary_mapG2[j[0]][j[1]]=4 #edges   きみどり？
        
        k=k+1
#            x=x+1
    binary_mapG2[i[0][0]][i[0][1]]=3
    binary_mapG2[i[1][0]][i[1][1]]=3










binary_mapGsum = copy.deepcopy(binary_map)
for y, x in zip(*np.where(skeleton)):
    # 隣接する骨格ピクセル数
    deg = sum(skeleton[y+dy, x+dx] 
              for dy, dx in neighbors
              if 0 <= y+dy < skeleton.shape[0] and 0 <= x+dx < skeleton.shape[1])
    
    binary_mapGsum[y][x]=deg+2





#plt.imshow(binary_mapG)
#plt.colorbar(d)


#plt.imshow(binary_mapG2)

#plt.show()


#グラフを表示する領域を，figオブジェクトとして作成。
fig = plt.figure()

#グラフを描画するsubplot領域を作成。
ax1 = fig.add_subplot(1, 2, 1)
ax2 = fig.add_subplot(1, 2, 2)

#各subplot領域にデータを渡す
im1=ax1.imshow(binary_mapG)
im2=ax2.imshow(binary_mapG2)

fig.colorbar(im1, ax=ax1)
fig.colorbar(im2, ax=ax2)

plt.show()



#print(len(G.nodes))
#print(len(G2.nodes))













for i in G2.edges(data=True):
    k=0
    for j in i[2]["path"]:
        if 0 < k < len(i[2]["path"])-1:
            binary_mapG2[j[0]][j[1]]=4 #edges   きみどり？





def nearest_edge_pixelwise(point, graph):
    """
    点 point=(y,x) がグラフ上のどのエッジ(pathピクセル列)に最も近いかを返す
    """
    min_dist = float("inf")
    nearest_edge = None
    nearest_pixel = None

    py, px = point

    for u, v, data in graph.edges(data=True):
        if "path" not in data:
            continue
        for (yy, xx) in data["path"]:
            dist = np.hypot(py - yy, px - xx)
            if dist < min_dist:
                min_dist = dist
                nearest_edge = (u, v)
                nearest_pixel = (yy, xx)
                nearest_edge_m=(((height-u[0])*res+y0, u[1]*res+x0),((height-v[0])*res+y0, v[1]*res+x0))

    return nearest_edge, nearest_pixel, min_dist, data["number"], nearest_edge_m




print(nearest_edge_pixelwise((height-int((4.478491787322395-y0)/res),int((9.587398932127211-x0)/res)), G))
print(height-int((4.478491787322395-y0)/res),int((9.587398932127211-x0)/res))