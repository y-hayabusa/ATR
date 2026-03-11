#!/usr/bin/python
import rospy
from std_msgs.msg import String
from geometry_msgs.msg import PoseWithCovarianceStamped
from layer2.msg import HTSkeletonList
robot_x = 0
robot_y = 0
human_x = 0
human_y = 0
def callback(msg):
    global robot_x, robot_y
    robot_x = msg.pose.pose.position.x
    robot_y = msg.pose.pose.position.y
def callback2(msg):
    global human_x, human_y
    human_x = msg.list[0].x
    human_y = msg.list[0].y
    rospy.loginfo("%s, %s", robot_x, human_x)
def main( ):
    global robot_x, robot_y, human_x, human_y
    rospy.init_node("my_movement")
    #sub
    rospy.Subscriber("pose", PoseWithCovarianceStamped, callback)
    rospy.Subscriber("ht_skeleton", HTSkeletonList, callback2)
    #pub
    #目的地推定
    
    rospy.spin()
if __name__ == "__main__":
    main()