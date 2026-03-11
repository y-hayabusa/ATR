#!/usr/bin/env python

import rosbag
import rospy
import numpy as np
import matplotlib.pyplot as plt
from cv_bridge import CvBridge
import sys
import os
import cv2

#
#cd ./catkin_ws/src/ros_class_yoshizawa/src
#


#args = sys.argv
#print(len(args))
#assert len(args)>=2, "you must specify the argument."


# get path
#filename=os.path.normpath(os.path.join(os.getcwd(),args[1]))
#filename=os.path.normpath(os.path.join(os.getcwd(),"../bag/2025-05-29-2.bag"))
filename=os.path.normpath(os.path.join(os.getcwd(),"../bag/2026-02-12-16-26-50.bag"))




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

#    if topic=="/usb_cam/image_raw":

#        bridge = CvBridge()
#        image_np = bridge.imgmsg_to_cv2(msg, "bgr8")

#    if topic=="/usb_4k/image_raw/compressed":
##        print(i)
#        np_arr = np.fromstring(msg.data, np.uint8)
#        #print(np_arr)
#        #print(len(np_arr))
#        image_np = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
#        #print(image_np)

    if topic=="/mjpeg_capture/image/compressed":
#        print(i)
        np_arr = np.fromstring(msg.data, np.uint8)
        #print(np_arr)
        #print(len(np_arr))
        image_np = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
        #print(image_np)

        print(i)
        name="../image/bag_image_2026-02-12-16-26-50_"+str(i)+".jpg"
        if image_np is None:
            print("none")
        else:
            cv2.imwrite(name, image_np)
            print("ok")

        i=i+1




bag.close()