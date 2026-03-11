#!/usr/bin/env python
import rospy
import tf
import math
from geometry_msgs.msg import Twist
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry

from ros_class_yoshizawa.srv import *

xlist=[3.88, 6.73, 11.23, 11.45, 11.45]
ylist=[-6.02, -5.93, -2.2, -0.38, 4.00]
x=0
y=0
xn=0
yn=0
wn=0
#XからY軸にどれだけまわしたか

def callbackTopic1(message):
  # input_topic1に届いたメッセージの処理
  # 目的地
  global x
  global y
  x=message.pose.position.x
  y=message.pose.position.y
  rospy.loginfo(message.pose)
  

def callbackTopic2(message):
  # input_topic1に届いたメッセージの処理
  # 現在位置から移動を与える
  global xn
  global yn
  global wn
  xn=message.pose.pose.position.x
  yn=message.pose.pose.position.y
  wn=tf.transformations.euler_from_quaternion((message.pose.pose.orientation.x, message.pose.pose.orientation.y, message.pose.pose.orientation.z, message.pose.pose.orientation.w))[2]
  #rospy.loginfo(xn)
  #rospy.loginfo(yn)
  #rospy.loginfo(wn)
  
  # コールバック関数内でメッセージを発信する場合がある
  #pub2.publish(pub_msg2) #送信
  

def hello_all():
  
  rospy.init_node('hello_all')
  
  pub1 = rospy.Publisher('cmd_vel', Twist, queue_size=20) #配信
  #pub2 = rospy.Publisher('output_topic2', OutputTopicType2)
  
  #rospy.Subscriber("/move_base_simple/goal", PoseStamped, callbackTopic1)
  
  
  # rospy.spin() は使いません
  # （spinは無限ループなので、ここで使ったら以下のループに入れなくなります）
  
  r = rospy.Rate(20) # XXhz
  i=0
  x=xlist[i]
  y=ylist[i]
  rospy.loginfo(x)
  rospy.loginfo(y)
  while not rospy.is_shutdown():
    rospy.Subscriber("odom", Odometry, callbackTopic2) #購読
    # ここでメッセージ作成
    pub_msg1 = Twist()
    a=(math.atan2(y-yn,x-xn)-wn+4*math.pi)%(2*math.pi)
    if a>math.pi:
      a=a-2*math.pi
    d=math.sqrt((y-yn)**2+(x-xn)**2)
    if math.pi/4>a>-(math.pi/4):
      pub_msg1.linear.x=min(0.5, d*1.0)
      #rospy.loginfo(d)
    else :
      rospy.loginfo(wn*180/math.pi)
      pub_msg1.linear.x=0.0
    pub_msg1.angular.z= min(1.0*a, 1.0)
    
    if d < 0.1:
      pub_msg1.linear.x=0.0
      pub_msg1.angular.z=0.0
      if i == 3:
        rospy.loginfo("fin")
        rospy.loginfo(d)
        service = rospy.ServiceProxy('open_door', OpenDoor)
        service(10)
        i=i+1
        x=xlist[i]
        y=ylist[i]
        while(True):
          service1 = rospy.ServiceProxy('door_status', DoorStatus)
          per=service1()
          if per.percent>=50.0:
            break
      elif i == 4:
        pub_msg1.linear.x=0.0
        pub_msg1.angular.z=0.0
      else:
        i=i+1
        x=xlist[i]
        y=ylist[i]
        rospy.loginfo("ok")
        rospy.loginfo(i)
        rospy.loginfo(d)
        rospy.loginfo(xn)
        rospy.loginfo(yn)
        rospy.loginfo(x)
        rospy.loginfo(y)
    
    
    #rospy.loginfo(d)
    
    
    pub1.publish(pub_msg1) #送信
    r.sleep()

if __name__ == '__main__':
  hello_all()
