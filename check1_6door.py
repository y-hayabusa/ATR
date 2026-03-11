#!/usr/bin/env python
import rospy
import tf
import math
from geometry_msgs.msg import Twist
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
import numpy

from ros_class_yoshizawa.srv import *

xlist=[3.88, 6.73, 11.23, 11.45, 11.03]
ylist=[-6.02, -5.93, -2.2, -0.38, 2.88]
ori1=tf.transformations.euler_from_quaternion((0.00, 0.00, -0.25,0.97))[2]
  
gocheck=0

#ぼーるxy、有無、ある時の距離、一番近いxy(ボールタッチ用)
applelist=[[3.53,-2.36,0,0.0,0.0,0.0],[6.40,-2.13,0,0.0,0.0,0.0],[8.48,-6.17,0,0.0,0.0,0.0],
           [14.89,-5.85,0,0.0,0.0,0.0],[18.09,0.10,0,0.0,0.0,0.0],[13.59,0.11,0,0.0,0.0,0.0],
           [1.68,0.36,0,0.0,0.0,0.0],[1.87,9.06,0,0.0,0.0,0.0],[6.81,2.62,0,0.0,0.0,0.0],
           [7.87,7.43,0,0.0,0.0,0.0], [13.80,9.14,0,0.0,0.0,0.0],[15.31,3.04,0,0.0,0.0,0.0],
           [17.26,2.83,0,0.0,0.0,0.0],[17.32,9.00,0,0.0,0.0,0.0],[17.32,14.02,0,0.0,0.0,0.0]]

scanrange=[]
anglemin=0
angleincre=0
x=0
y=0
xn=0
yn=0
wn=0
fincheck=0
startcheck=0
xed=0#たした
#XからY軸にどれだけまわしたか

def callbackTopic1(message):
  # input_topic1に届いたメッセージの処理
  # 目的地
  global x
  global y
  x=message.pose.position.x
  y=message.pose.position.y
  rospy.loginfo(message.pose)



def goto():
    #いどう

    global gocheck
    global xed #たした


    pub_msg1 = Twist()

    a=(math.atan2(y-yn,x-xn)-wn+4*math.pi)%(2*math.pi)
    
    if a>math.pi:
      a=a-2*math.pi
    
    d=math.sqrt((y-yn)**2+(x-xn)**2)
    if math.pi/4>a>-(math.pi/4):
    #if math.pi/8>a>-(math.pi/8):
      pub_msg1.linear.x=min(1.0, d*0.5)
      #pub_msg1.linear.x=min([0.5, d*1.0,xed+0.01])
      #rospy.loginfo(d)
    else :
      #rospy.loginfo(wn*180/math.pi)
      pub_msg1.linear.x=0.0
    #pub_msg1.angular.z= min(1.0*a, 1.0)
    pub_msg1.angular.z= numpy.sign(a)*min([1.0,0.5*abs(a)])
    
    if d < 0.1:
      pub_msg1.linear.x=0.0
      pub_msg1.angular.z=0.0
      gocheck=1
    ababa=[gocheck,d]
    #rospy.loginfo(ababa)
    rospy.loginfo("start,d")
    rospy.loginfo(d)
    rospy.loginfo("c,vx,cz") 
    rospy.loginfo(a*180/math.pi)
    rospy.loginfo(pub_msg1.linear.x)
    rospy.loginfo(pub_msg1.angular.z)
    rospy.loginfo("xy") 
    rospy.loginfo(x)
    rospy.loginfo(y)
    rospy.loginfo("xnynwn") 
    rospy.loginfo(xn)
    rospy.loginfo(yn)
    rospy.loginfo(wn)
    rospy.loginfo("end") 

    xed=pub_msg1.linear.x
    return pub_msg1

def applecheck():
    #有無
    rospy.Subscriber("/scan", LaserScan, callbackScan)







def callbackScan(message):
  global scanrange
  global angleincre
  global anglemin
  global fincheck
  global applelist
  global startcheck

  if startcheck==1:

    scanrange=message.ranges
    anglemin=message.angle_min
    angleincre=message.angle_increment



  
    i=0
    #rospy.loginfo(scanrange)
    #rospy.loginfo(len(scanrange))
    while i<len(scanrange):
      checkx=scanrange[i]*math.cos(anglemin+angleincre*i+wn)+xn
      checky=scanrange[i]*math.sin(anglemin+angleincre*i+wn)+yn
      
      #rospy.loginfo(set)
      j=0
      while j<15:
        if (applelist[j][0]-checkx)**2+(applelist[j][1]-checky)**2<=0.3**2:
          applelist[j][2]=1
          if (applelist[j][3]==0.0)or(applelist[j][3]>=scanrange[i]):
            applelist[j][3]=scanrange[i]
            #applelist[j][4]=(scanrange[i]+0.05)*math.cos(anglemin+angleincre*i+wn)+xn
            #applelist[j][5]=(scanrange[i]+0.05)*math.sin(anglemin+angleincre*i+wn)+yn
            applelist[j][4]=checkx
            applelist[j][5]=checky

            test=[j,i]
            rospy.loginfo(test)
          set=[checkx,checky,i,j]
          rospy.loginfo(set)
        j=j+1

      i=i+1
      rospy.loginfo(i)
    if i == len(scanrange):
      fincheck=1
      startcheck=0
    else:
      fincheck=0
    rospy.loginfo(fincheck)
      


  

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
  global x 
  global y
  global fincheck
  global startcheck
  global gocheck
  
  rospy.init_node('hello_all')

  
  pub1 = rospy.Publisher('cmd_vel', Twist, queue_size=20) #配信
  #pub2 = rospy.Publisher('output_topic2', OutputTopicType2)
  
  #rospy.Subscriber("/move_base_simple/goal", PoseStamped, callbackTopic1)
  
  
  # rospy.spin() は使いません
  # （spinは無限ループなので、ここで使ったら以下のループに入れなくなります）
  
  r = rospy.Rate(20) # XXhz
  sec=0
  gocheck=0
  doorF=0
  rospy.loginfo(sec)
  while not rospy.is_shutdown():
    rospy.Subscriber("odom", Odometry, callbackTopic2) #購読
    # ここでメッセージ作成

    pub_msg1 = Twist()
    
    if sec==0:
      if (wn >= 0)or(wn<=ori1):
        pub_msg1.angular.z= 1.0
        pub_msg1.linear.x=0.0
      else:
        #ここで1チェック　あればsec101、なければsec1
        startcheck=1
        applecheck()
        if fincheck==1:
          if applelist[0][2]==1:
            sec=101
          else:
            sec=1
          rospy.loginfo("fincheck") 
          rospy.loginfo(fincheck)  #1

          fincheck = 0
          startcheck=0
          rospy.loginfo("sec") 
          rospy.loginfo(sec)  #1,101
        
    elif sec==1:
      #to1
      x=xlist[0]
      y=ylist[0]
      #rospy.loginfo(x)
      #rospy.loginfo(y)
      pub_msg1=goto()
      rospy.loginfo(gocheck)
      if gocheck==1:
        gocheck=0
        sec=2
        rospy.loginfo("sec") 
        rospy.loginfo(sec)

    elif sec==101:
      x=applelist[0][4]
      y=applelist[0][5]
      pub_msg1=goto()
      rospy.loginfo(gocheck)
      if gocheck==1:
        gocheck=0
        sec=1
        rospy.loginfo("sec") 
        rospy.loginfo(sec)

    elif sec==2:
        #ここで3チェック　あればsec102、なければsec3
        startcheck=1
        applecheck()
        if fincheck==1:
          if applelist[2][2]==1:
            sec=102
          else:
            sec=3
          rospy.loginfo("fincheck") 
          rospy.loginfo(fincheck)  #1

          fincheck = 0
          startcheck=0
          rospy.loginfo("sec") 
          rospy.loginfo(sec)  #3,102

    elif sec==3:
      #to1
      x=xlist[1]
      y=ylist[1]
      #rospy.loginfo(x)
      #rospy.loginfo(y)
      pub_msg1=goto()
      if gocheck==1:
        gocheck=0
        sec=4
        rospy.loginfo("sec") 
        rospy.loginfo(sec)

    elif sec==102:
      x=applelist[2][4]
      y=applelist[2][5]
      pub_msg1=goto()
      if gocheck==1:
        sec=4
        gocheck=0
        rospy.loginfo("sec") 
        rospy.loginfo(sec)

    elif sec==4:
        #ここで2チェック　
        startcheck=1
        applecheck()
        if fincheck==1:
            if applelist[1][2]==1:
              sec=103
            else:
              sec=5
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0
            startcheck=0
            rospy.loginfo("sec") 
            rospy.loginfo(sec)  #3,102

    elif sec==103:
      x=applelist[1][4]
      y=applelist[1][5]
      pub_msg1=goto()
      if gocheck==1:
        sec=6
        gocheck=0
        rospy.loginfo("sec") 
        rospy.loginfo(sec)

    elif sec==5:
        #ここで4チェック　
        startcheck=1
        applecheck()
        if fincheck==1:
            if applelist[3][2]==1:
              sec=104
            else:
              sec=8
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0
            startcheck=0
            rospy.loginfo("sec") 
            rospy.loginfo(sec)  #3,102

    elif sec==6:
        #ここで4チェック　
        startcheck=1
        applecheck()
        if fincheck==1:
            if applelist[3][2]==1:
              sec=104
            else:
              sec=7
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0
            startcheck=0
            rospy.loginfo("sec") 
            rospy.loginfo(sec)  #3,102


    elif sec==7:
      x=xlist[2]
      y=ylist[2]
      pub_msg1=goto()
      if gocheck==1:
        sec=8
        gocheck=0
        rospy.loginfo("sec") 
        rospy.loginfo(sec)

    elif sec==104:
      x=applelist[3][4]
      y=applelist[3][5]
      pub_msg1=goto()
      if gocheck==1:
        sec=8
        gocheck=0
        rospy.loginfo("sec") 
        rospy.loginfo(sec)

    elif sec==8:
        #ここで5チェック　
        startcheck=1
        applecheck()
        if fincheck==1:
            if applelist[4][2]==1:
              sec=105
            else:
              sec=9
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0
            startcheck=0
            rospy.loginfo("sec") 
            rospy.loginfo(sec)  #3,102


    elif sec==105:
      x=applelist[4][4]
      y=applelist[4][5]
      pub_msg1=goto()
      if gocheck==1:
        sec=9
        gocheck=0
        rospy.loginfo("sec") 
        rospy.loginfo(sec)

    elif sec==9:
        #ここで6チェック　
        startcheck=1
        applecheck()
        if fincheck==1:
            if applelist[5][2]==1:
              sec=106
            else:
              sec=10
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0
            startcheck=0
            rospy.loginfo("sec") 
            rospy.loginfo(sec)  #3,102

    elif sec==106:
      x=applelist[5][4]
      y=applelist[5][5]
      pub_msg1=goto()
      if gocheck==1:
        sec=10
        gocheck=0
        rospy.loginfo("sec") 
        rospy.loginfo(sec)
      
    elif sec==10:
      x=xlist[3]
      y=ylist[3]
      pub_msg1=goto()
      if gocheck==1:
        sec=11
        gocheck=0
        rospy.loginfo("sec") 
        rospy.loginfo(sec)


    elif sec==11:
      if doorF==0:
        service = rospy.ServiceProxy('open_door', OpenDoor)
        service(10)
        doorF=2
      x=xlist[4]
      y=ylist[4]
#      while(True):
 #       service1 = rospy.ServiceProxy('door_status', DoorStatus)
  #      per=service1()
   #     if per.percent>=10.0:
    #      doorF=1
     #     break
      
      service1 = rospy.ServiceProxy('door_status', DoorStatus)
      per=service1()
      if per.percent>=10.0:
        doorF=1
      pub_msg1.angular.z= 0.0
      pub_msg1.linear.x=0.0
      rospy.loginfo(doorF)
      if doorF==1:
        pub_msg1=goto()
      if gocheck==1:
        sec=12
        gocheck=0
        rospy.loginfo("sec") 
        rospy.loginfo(sec)
      
    
    else:
      rospy.loginfo("finish")
      rospy.loginfo(applelist)
      #rospy.loginfo(scanrange)
      #rospy.loginfo(len(scanrange))
      ans=[]
      k=0
      while k<15:
        if applelist[k][2]==1:
          ans.append(k+1)
        k=k+1
      rospy.loginfo(ans)
      break

      
   
    
    
    pub1.publish(pub_msg1) #送信
    r.sleep()

if __name__ == '__main__':
  hello_all()
