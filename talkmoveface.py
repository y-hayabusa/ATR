#!/usr/bin/env python





import rospy

from std_msgs.msg import String

from std_srvs.srv import Empty, EmptyResponse

import tf
import math
import tf

from geometry_msgs.msg import PoseWithCovarianceStamped

from geometry_msgs.msg import PoseStamped


from layer2.msg import HTEntityList

from robovie_upperaxis.msg import UpperAxes





def callbackTopic2(message):
  # input_topic1に届いたメッセージの処理
  # 現在位置から移動を与える
  global xn
  global yn
  global n
  global xf
  global yf

  xn=message.pose.pose.position.x
  yn=message.pose.pose.position.y

  if ((xn!=0)or(yn!=0))and(n==0):
     xf=xn
     yf=yn
     rospy.loginfo(xn)
     rospy.loginfo(yn)
     rospy.loginfo("set")
     n=1

  #rospy.loginfo(xn)
  #rospy.loginfo(yn)


def callbackTopic(message1):
  #rospy.loginfo("a")
  # input_topic1に届いたメッセージの処理
  # 現在位置から移動を与える
  global xh
  global yh

  xh=message1.list[0].x
  yh=message1.list[0].y
  #rospy.loginfo("a")

  #rospy.loginfo(xh)
  #rospy.loginfo(yh)  


def move():
  global pub1, moves
  pub_msg1 = PoseStamped()
  pub_msg1.header.stamp=rospy.Time.now()
  pub_msg1.header.frame_id="map"

  xto=xh-xn
  yto=yh-yn

  d=math.sqrt(xto**2+yto**2)
  if d<1:
    xto=0
    yto=0
    moves=0
    
  else:
    xto=xto*(d-1)/d+xn
    yto=yto*(d-1)/d+yn

    pub_msg1.pose.position.x=xto
    pub_msg1.pose.position.y=yto
    q = tf.transformations.quaternion_from_euler(0, 0, math.atan2(yto,xto))
    pub_msg1.pose.orientation.x=q[0]
    pub_msg1.pose.orientation.y=q[1]
    pub_msg1.pose.orientation.z=q[2]
    pub_msg1.pose.orientation.w=q[3]

    rospy.loginfo(d)
    rospy.loginfo(pub_msg1)
    pub1.publish(pub_msg1)


def movefin():
  global pub1, movef
  pub_msg1 = PoseStamped()
  pub_msg1.header.stamp=rospy.Time.now()
  pub_msg1.header.frame_id="map"

  #xto=xf-xn
  #yto=yf-yn
  #rospy.loginfo(xf)
  #rospy.loginfo(yf)
  #rospy.loginfo(xn)
  #rospy.loginfo(yn)  
  #rospy.loginfo(xto)
  #rospy.loginfo(yto)
  #d=math.sqrt(xto**2+yto**2)
  #if d<0.1:
  #  xto=0
  #  yto=0
  #  movef=0
  #else:
  #xto=xto*(d-1)/d
  #yto=yto*(d-1)/d

  pub_msg1.pose.position.x=xf
  pub_msg1.pose.position.y=yf
  pub_msg1.pose.orientation.w=1.0

  #rospy.loginfo(d)
  rospy.loginfo(pub_msg1)
  pub1.publish(pub_msg1)





def start():
    global pub, pub1, move_pub
    rospy.init_node('starttalkmove')
    rospy.loginfo("please talk konnichiwa")

    rospy.Subscriber("transcript", String, callback)
    pub=rospy.Publisher('in', String, queue_size=10)

    pub1=rospy.Publisher('/move_base_simple/goal', PoseStamped, queue_size=10)
    rospy.Subscriber("ht", HTEntityList, callbackTopic)#人の位置
    rospy.Subscriber("pose", PoseWithCovarianceStamped, callbackTopic2) #現在位置
    move_pub=rospy.Publisher('upper/set_angle', UpperAxes, queue_size=10)

    #rospy.spin()

    r = rospy.Rate(20) # XXhz
    while not rospy.is_shutdown():
#        if moves==1:
#            move()

#        if movef==1:
#            movefin()

        nan=float("nan")
        move_msg = UpperAxes()
        move_msg.priority = True
        move_msg.duration = 1.0
        move_msg.values = [nan, nan, nan, nan, nan, nan, nan, nan, 0, 0, 30]
        move_pub.publish(move_msg)
        rospy.sleep(1.0)
        move_msg.values = [nan, nan, nan, nan, nan, nan, nan, nan, 0, 0, 0]
        move_pub.publish(move_msg)
        rospy.sleep(1.0) 



        r.sleep()



def callback(msg):
    global f, moves, movef,n
    utterance = msg.data

    #rospy.loginfo("utterance")
    #rospy.loginfo(utterance)

    if "こんにちは" in utterance:
        f=1
        n=2
        msg.data="こんにちは。あなたの名前はなんですか"
        moves=1
        move()
        rospy.loginfo(f)



    if ("ばいばい" in utterance)or("バイバイ" in utterance):
        msg.data="今の会話内容をまとめた後にばいばいと言ってください"
        pub.publish(msg)
      
        movefin()
        f=0
        movef=1
        rospy.loginfo(f)




    if f==1:
        pub.publish(msg)
        nan=float("nan")
        move_msg = UpperAxes()
        move_msg.priority = True
        move_msg.duration = 1.0
        move_msg.values = [nan, nan, nan, nan, nan, nan, nan, nan, 0, 0, 30]
        move_pub.publish(move_msg)
        rospy.sleep(2.0)
        move_msg.values = [nan, nan, nan, nan, nan, nan, nan, nan, 0, 0, 0]
        move_pub.publish(move_msg)
        rospy.sleep(2.0)





        
        




if __name__ == "__main__":
    f=0
    n=0

    xn=0
    yn=0
    xh=0
    yh=0
    yf=0
    xf=0

    moves=0
    movef=0
    start()





