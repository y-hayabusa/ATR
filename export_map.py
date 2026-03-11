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

#
#cd ./catkin_ws/src/ros_class_yoshizawa/src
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


a=plt.imshow(imG)
plt.colorbar(a)
plt.show()



binary_map = np.where(imG >= 250, 255, 0)  # 障害物
b=plt.imshow(binary_map)
plt.colorbar(b)
plt.show()

print(binary_map.dtype)
binary_map = binary_map.astype('uint8')
dist_transform = cv2.distanceTransform(binary_map, cv2.DIST_L2, 5)

c=plt.imshow(dist_transform)
plt.colorbar(c, cmap='hot')
plt.show()

skeleton, dist_on_skel = medial_axis(binary_map != 0, return_distance=True)

e=plt.imshow(skeleton)
#plt.colorbar(e)
plt.show()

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




image = np.array([[0, 0, 0, 0, 0],
                  [0, 1, 1, 1, 0],
                  [0, 1, 0, 1, 0],
                  [0, 1, 1, 1, 0],
                  [0, 0, 0, 0, 0]], dtype=bool)

# メディアルアクシスを計算
skeleton, distance = medial_axis(image, return_distance=True)

print("Medial Axis:")
print(skeleton)
print("Distance Transform:")
print(distance)