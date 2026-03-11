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
filename=os.path.normpath(os.path.join(os.getcwd(),"../bag/2025-05-29-2.bag"))



print(filename)

# read from bag file
bag = rosbag.Bag(filename)

i=0

tlist=[]
imglist=[]
dtime=[]
dlist=[]

for topic, msg, t in bag.read_messages():
#    if topic=="/videofile/image_raw/compressed":
#        print(i)
#        np_arr = np.fromstring(msg.data, np.uint8)
        #print(np_arr)
        #print(len(np_arr))
#        image_np = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
        #print(image_np)
    if topic=="/pose_6d":
        dtime.append(t.secs+t.nsecs/1000000000)
        dlist.append([msg.pose.pose.position.x, msg.pose.pose.position.y, tf.transformations.euler_from_quaternion((msg.pose.pose.orientation.x, msg.pose.pose.orientation.y, msg.pose.pose.orientation.z, msg.pose.pose.orientation.w))[2]])

    if topic=="/usb_cam/image_raw":

        

        tlist.append(t.secs+t.nsecs/1000000000)

        bridge = CvBridge()
        image_np = bridge.imgmsg_to_cv2(msg, "bgr8")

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