#!/usr/bin/env python
import rospy
import tf
import math
import tf2_ros
from geometry_msgs.msg import Twist
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry
import geometry_msgs.msg
import nav_msgs.msg

from ros_class_yoshizawa.srv import *


if __name__ == '__main__':
    rospy.init_node("tf2_listener")

    tfBuffer=tf2_ros.Buffer()
    listener=tf2_ros.TransformListener(tfBuffer)

    rate=rospy.Rate(10.0)

    while not rospy.is_shutdown():
        trans=tfBuffer.lookup_transform("odom","base_link",rospy.Time())

        rate.sleep