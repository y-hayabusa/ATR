#!/usr/bin/env python
import rospy
import tf2_geometry_msgs
from geometry_megs.megs import PointStamped, Point


pt=Point(1,2,0)

pt2=tf2_geometry_msgs.do_transform_point(PointStamped(point=pt),trans).point

rospy.loginfo(pt)
rospy.roginfo(pt2)