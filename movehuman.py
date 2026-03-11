#!/usr/bin/env python
import rospy
import tf
import math

from geometry_msgs.msg import PoseWithCovarianceStamped

from geometry_msgs.msg import PoseStamped


from layer2.msg import HTEntityList

xn=0
yn=0
xh=0
yh=0

def callbackTopic2(message):
  # input_topic1に届いたメッセージの処理
  # 現在位置から移動を与える
  global xn
  global yn

  xn=message.pose.pose.position.x
  yn=message.pose.pose.position.y

  #rospy.loginfo(xn)
  #rospy.loginfo(yn)


def callbackTopic(message1):
  #rospy.loginfo("a")
  # input_topic1に届いたメッセージの処理
  # 現在位置から移動を与える
  global xh
  global yh
  global f
  global n

  xh=message1.list[0].x
  yh=message1.list[0].y
  #rospy.loginfo("a")
  if n==0:
    n=1
    f=0
  #rospy.loginfo(xh)
  #rospy.loginfo(yh)  


def move():
  global pub
  pub_msg1 = PoseStamped()
  pub_msg1.header.stamp=rospy.Time.now()
  pub_msg1.header.frame_id="map"

  xto=xh-xn
  yto=yh-yn
  #rospy.loginfo("%s, %s", xn, yn)
  #rospy.loginfo("%s, %s", xh, yh)
  #rospy.loginfo("%s, %s", xto, yto)
  d=math.sqrt(xto**2+yto**2)
  if d<1:
    xto=0
    yto=0
  else:
    xto=xto*(d-1)/d
    yto=yto*(d-1)/d

  pub_msg1.pose.position.x=xto
  pub_msg1.pose.position.y=yto
  pub_msg1.pose.orientation.w=1.0
  #rospy.loginfo("%s, %s", xto, yto)
  #rospy.loginfo(d)
  rospy.loginfo(pub_msg1)
  pub.publish(pub_msg1)


  

def hello_all():
  global pub,f
  rospy.init_node('hello_all')
  pub=rospy.Publisher('/move_base_simple/goal', PoseStamped, queue_size=10)
  rospy.Subscriber("ht", HTEntityList, callbackTopic)#人の位置
  rospy.Subscriber("pose", PoseWithCovarianceStamped, callbackTopic2) #現在位置
    # ここでメッセージ作成

  
  

  #rospy.spin()
  f=1
  r = rospy.Rate(20) # XXhz
  while not rospy.is_shutdown():
    if f==0:
      move()
      f=1
    r.sleep()


  
if __name__ == '__main__':
  n=0
  hello_all()
