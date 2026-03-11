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

xlist=[3.88, 6.73, 11.23, 11.45, 11.03, 13.77, 16.55, 16.26, 16.08, 8.00]
#ylist=[-6.02, -5.93, -2.2, -0.38, 2.88, 3.82, 3.78, 9.68, 12.21, 3.14]
ylist=[-6.02, -5.93, -2.2, 0.6, 2.88, 3.82, 3.78, 9.68, 12.21, 3.14]
ori1=tf.transformations.euler_from_quaternion((0.00, 0.00, -0.25,0.97))[2]

scanrange=[]
anglemin=0
angleincre=0
x=0
y=0
xn=0
yn=0
wn=0
xed=0
fincheck=0


#ぼーるxy、有無、ある時の距離、一番近いxy(ボールタッチ用)
applelist=[[3.53,-2.36,0,0.0,0.0,0.0],[6.40,-2.13,0,0.0,0.0,0.0],[8.48,-6.00,0,0.0,0.0,0.0],
           [14.89,-5.85,0,0.0,0.0,0.0],[18.09,0.10,0,0.0,0.0,0.0],[13.59,0.11,0,0.0,0.0,0.0],
           [1.68,0.36,0,0.0,0.0,0.0],[1.87,9.06,0,0.0,0.0,0.0],[6.81,2.62,0,0.0,0.0,0.0],
           [7.87,7.43,0,0.0,0.0,0.0], [13.80,9.14,0,0.0,0.0,0.0],[15.31,3.04,0,0.0,0.0,0.0],
           [17.26,2.83,0,0.0,0.0,0.0],[17.32,9.00,0,0.0,0.0,0.0],[17.32,14.02,0,0.0,0.0,0.0]]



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
      pub_msg1.linear.x=min(1.0, d, xed+0.01)
      #pub_msg1.linear.x=min([0.5, d*1.0,xed+0.01])
      #rospy.loginfo(d)
    else :
      #rospy.loginfo(wn*180/math.pi)
      pub_msg1.linear.x=0.0
    #pub_msg1.angular.z= min(1.0*a, 1.0)
    pub_msg1.angular.z= numpy.sign(a)*min([1.0,2*abs(a)])
    
    if d < 0.1:
      pub_msg1.linear.x=0.0
      pub_msg1.angular.z=0.0
      gocheck=1
    ababa=[gocheck,d]
    #rospy.loginfo(ababa)
    #rospy.loginfo("start,d")
    #rospy.loginfo(d)
    #rospy.loginfo("c,vx,cz") 
    #rospy.loginfo(a*180/math.pi)
    #rospy.loginfo(pub_msg1.linear.x)
    #rospy.loginfo(pub_msg1.angular.z)
    #rospy.loginfo("xy") 
    #rospy.loginfo(x)
    #rospy.loginfo(y)
    #rospy.loginfo("xnynwn") 
    #rospy.loginfo(xn)
    #rospy.loginfo(yn)
    #rospy.loginfo(wn)
    #rospy.loginfo("end") 

    xed=pub_msg1.linear.x
    return pub_msg1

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

def applecheck(scanrange,angleincre,anglemin):
    #有無


    global fincheck
    global applelist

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
      #rospy.loginfo(i)
    if i == len(scanrange):
      fincheck=1

    else:
      fincheck=0
    rospy.loginfo(fincheck)

def callbackScan(message):
    global scanrangein
    global angleincrein
    global angleminin





    scanrangein=message.ranges
    angleminin=message.angle_min
    angleincrein=message.angle_increment



  






def main_all():
  global x 
  global y
  global fincheck

  global gocheck
  
  rospy.init_node('hello_all')

  
  pub1 = rospy.Publisher('cmd_vel', Twist, queue_size=20) #配信

  
  r = rospy.Rate(20) # XXhz
  sec=0
  gocheck=0
  doorF=0
  applecheckF=0
  firstF=0
  beforsec=0
  applesum=0
  z=0
  f8=0
  f35=0
  rospy.loginfo(sec)
  rospy.Subscriber("odom", Odometry, callbackTopic2) #購読
  rospy.Subscriber("/scan", LaserScan, callbackScan)

  while not rospy.is_shutdown():
    #rospy.Subscriber("odom", Odometry, callbackTopic2) #購読
    # ここでメッセージ作成

    pub_msg1 = Twist()

    if sec==0:
      if (wn >= 0)or(wn<=ori1):
        pub_msg1.angular.z= 1.0
        pub_msg1.linear.x=0.0
        firstF=1
      else:
        #ここで1チェック　あればsec101、なければsec1
        pub_msg1.angular.z= 0.0
        pub_msg1.linear.x=0.0
        if firstF==1:
          firstF=0
        else:
          if applecheckF==0:
            applecheckF=1
            applecheck(scanrangein,angleincrein,angleminin)
          
          else:
            if fincheck==1:
              if applelist[0][2]==1:
                beforsec=sec
                sec=101
              else:
                beforsec=sec
                sec=1
              rospy.loginfo("fincheck") 
              rospy.loginfo(fincheck)  #1
              applecheckF=0
              fincheck = 0
        
              #rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
              rospy.loginfo(sec)  #1,101



    elif sec==1:
      #to1
      x=xlist[0]
      y=ylist[0]
      #rospy.loginfo(x)
      #rospy.loginfo(y)
      pub_msg1=goto()
      #rospy.loginfo(gocheck)
      if gocheck==1:
        gocheck=0
        beforsec=sec
        sec=2
        #rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
           
        rospy.loginfo(sec)

    elif sec==101:
      x=applelist[0][4]
      y=applelist[0][5]
      pub_msg1=goto()
      rospy.loginfo(gocheck)
      if gocheck==1:
        gocheck=0
        beforsec=sec
        sec=1
        #rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
          
        rospy.loginfo(sec)


    elif sec==2:
        #ここで3チェック　あればsec102、なければsec3
 
        if applecheckF==0:
          applecheckF=1
          applecheck(scanrangein,angleincrein,angleminin)
          
        else:
          
          if fincheck==1:
            applecheckF=0
            if applelist[2][2]==1:
              beforsec=sec
              sec=102
            else:
              beforsec=sec
              sec=3
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0

            #rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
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
        beforsec=sec
        sec=4
        #rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
        rospy.loginfo(sec)

    elif sec==102:
      x=applelist[2][4]
      y=applelist[2][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=4
        gocheck=0
        #rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
        rospy.loginfo(sec)


    elif sec==4:
        #ここで2チェック　
        if applecheckF==0:
          
          applecheckF=1
          applecheck(scanrangein,angleincrein,angleminin)
        else:

          if fincheck==1:
            applecheckF=0
            if applelist[1][2]==1:
              beforsec=sec
              sec=103
            else:
              beforsec=sec
              f35=f35+1
              sec=5
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1
        
            fincheck = 0
           # rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            rospy.loginfo(sec)  #3,102



    elif sec==103:
      x=applelist[1][4]
      y=applelist[1][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=6
        gocheck=0
      #  rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        rospy.loginfo(sec)

    elif sec==5:
        #ここで4チェック　
        if applecheckF==0:
          applecheckF=1
          if beforsec!=4:
            applecheck(scanrangein,angleincrein,angleminin)
          else:
            fincheck=1
        else:
          
          if fincheck==1:
            applecheckF=0
            if applelist[3][2]==1:
              beforsec=sec
              sec=104
            else:
              beforsec=sec
              f35=f35+1
              sec=8
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1
       
            fincheck = 0

         #   rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            rospy.loginfo(sec)  #3,102



    
    elif sec==6:
        #ここで4チェック　
        if applecheckF==0:
          applecheckF=1
          applecheck(scanrangein,angleincrein,angleminin)
        else:
          if fincheck==1:
            applecheckF=0
            if applelist[3][2]==1:
              beforsec=sec
              sec=104
            else:
              beforsec=sec
              sec=7
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0
  
         #   rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            rospy.loginfo(sec)  #3,102


    elif sec==7:
      x=xlist[2]
      y=ylist[2]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=8
        gocheck=0
      #  rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        rospy.loginfo(sec)





    elif sec==104:
      x=applelist[3][4]
      y=applelist[3][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=8
        gocheck=0
      #  rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        rospy.loginfo(sec)

    elif sec==8:
        #ここで5チェック　
        if applecheckF==0:
          applecheckF=1
          if beforsec!=5:
            applecheck(scanrangein,angleincrein,angleminin)
          else:
            fincheck=1

        else:
          if fincheck==1:
            applecheckF=0
            if applelist[4][2]==1:
              beforsec=sec
              sec=105
            else:
              beforsec=sec
              f35=f35+1
              sec=9
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0
            

           # rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            rospy.loginfo(sec)  #3,102




    elif sec==105:
      x=applelist[4][4]
      y=applelist[4][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=9
        gocheck=0
      #  rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        rospy.loginfo(sec)

    elif sec==9:
        #ここで6チェック　
        if applecheckF==0:
          applecheckF=1
          if beforsec!=8:
            applecheck(scanrangein,angleincrein,angleminin)
          else:
            fincheck=1
        else:
          if fincheck==1:
            applecheckF=0
            if applelist[5][2]==1:
              beforsec=sec
              sec=106
            else:
              beforsec=sec
              if f35==3:
                sec=35
              else:
                sec=10
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0
     
          #  rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            rospy.loginfo(sec)  #3,102



    elif sec==35:
      x=xlist[2]
      y=ylist[2]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=10
        gocheck=0
      #  rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        rospy.loginfo(sec)


    elif sec==106:
      x=applelist[5][4]
      y=applelist[5][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=10
        gocheck=0
     #   rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        rospy.loginfo(sec)
      
    elif sec==10:
      x=xlist[3]
      y=ylist[3]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=11
        gocheck=0
      #  rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        rospy.loginfo(sec)








    elif sec==11:
      if doorF==0:
        service = rospy.ServiceProxy('open_door', OpenDoor)
        #service(5)
        service(5)
        doorF=2
      x=xlist[4]
      y=ylist[4]

      if doorF==2:
        service1 = rospy.ServiceProxy('door_status', DoorStatus)
        per=service1()
        if per.percent>=30.0:
          doorF=1
      #pub_msg1.angular.z= 0.0    numpy.sign(math.pi/2-wn)*min([1.0,2*abs(math.pi/2-wn)])

  
      if (math.pi/2-wn)>math.pi:
        rad=math.pi/2-wn-2*math.pi
      else:
        rad=math.pi/2-wn
      pub_msg1.angular.z= numpy.sign(rad)*min([1.0,2*abs(rad)])
      pub_msg1.linear.x=0.0


    
      #rospy.loginfo(doorF)
      if doorF==1:
        pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=12
        gocheck=0
       # rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        rospy.loginfo(sec)




#ここまでドア＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃＃


    elif sec==12:
      service1 = rospy.ServiceProxy('door_status', DoorStatus)
      per=service1()    
      #if per.percent<=1.0:
      if per.percent<=100.0:    
             #ここで9チェック　
        if applecheckF==0:
          applecheckF=1
          applecheck(scanrangein,angleincrein,angleminin)       

        else:
          if fincheck==1:
            applecheckF=0
            if applelist[8][2]==1:
              beforsec=sec
              sec=107
              f8=1
            else:
              beforsec=sec
              sec=13
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0

           # rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
            rospy.loginfo(sec)  #3,102

    elif sec==107:
      x=applelist[8][4]
      y=applelist[8][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=13
        gocheck=0
      #  rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
        
        rospy.loginfo(sec)


    elif sec==13:
        #ここで7チェック　


      if applecheckF==0:
          
        applecheckF=1
        if beforsec!=12:
          applecheck(scanrangein,angleincrein,angleminin)
        else:
          fincheck=1
      else:
        if fincheck==1:
            applecheckF=0
            if applelist[6][2]==1:
              beforsec=sec
              sec=108
              f8=1
            else:
              beforsec=sec
              sec=14
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0
  
           # rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            
            rospy.loginfo(sec)  #3,102

    elif sec==108:
      x=applelist[6][4]
      y=applelist[6][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=22
        gocheck=0
 #       rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            
        rospy.loginfo(sec)


    elif sec==22:
      if (wn<0)or(wn>math.pi/2):

        pub_msg1.angular.z= -1.0
        pub_msg1.linear.x=0.0

      else:
        beforsec=sec
        sec=14

  #      rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            
        rospy.loginfo(sec)







    elif sec==14:
      if f8==0:
              
        if z<15:
          if applelist[z][2]==1:
            applesum=applesum+1
          z=z+1
        else:
          if applesum<5:
            #8check
            sec=15
   #         rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            
            rospy.loginfo(sec)
          else:
            #nowcheck to 10 11 12 13
            sec=17
    #        rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            
            rospy.loginfo(sec)
      else:
        #now 9 7
        sec=20
     #   rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            
        rospy.loginfo(sec)



    elif sec==15:
      x=xlist[9]
      y=ylist[9]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=16
        gocheck=0
      #  rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
        
        rospy.loginfo(sec)
          

    elif sec==16:
        #ここで8チェック　
      if applecheckF==0:
          
        applecheckF=1
        applecheck(scanrangein,angleincrein,angleminin)
      else:
        if fincheck==1:
            applecheckF=0
            if applelist[7][2]==1:
              beforsec=sec
              sec=109
            else:
              beforsec=sec
              sec=17
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0

       #     rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            
            rospy.loginfo(sec)  #3,102
      
    elif sec==109:
      x=applelist[7][4]
      y=applelist[7][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=17
        gocheck=0
     #   rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
             
        rospy.loginfo(sec)

    elif sec==17:
        #ここで10チェック　
 
      if applecheckF==0:
        applecheckF=1
        if (beforsec!=13)or(beforsec!=16):
          applecheck(scanrangein,angleincrein,angleminin)
        else:
          fincheck=1
      else:
        if fincheck==1:
            applecheckF=0
            if applelist[9][2]==1:
              beforsec=sec
              sec=110
            else:
              beforsec=sec
              sec=18
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0
           
      #      rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
            rospy.loginfo(sec)  #3,102


    elif sec==110:
      x=applelist[9][4]
      y=applelist[9][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=18
        gocheck=0
       # rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        
        rospy.loginfo(sec)

    elif sec==18:
        #ここで11チェック　
      if applecheckF==0:
        applecheckF=1
        if beforsec!=17:
          applecheck(scanrangein,angleincrein,angleminin)
        else:
          fincheck=1
      else:
        if fincheck==1:
            applecheckF=0
            if applelist[10][2]==1:
              beforsec=sec
              sec=111
            else:
              beforsec=sec
              sec=19
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0

        #    rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            
            rospy.loginfo(sec)  #3,102


    elif sec==111:
      x=applelist[10][4]
      y=applelist[10][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=19
        gocheck=0
    #    rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        
        rospy.loginfo(sec)

    elif sec==19:
      x=xlist[5]
      y=ylist[5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=23
        gocheck=0
     #   rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
        
        rospy.loginfo(sec)

    elif sec==20:
        #ここで8チェック　
      if applecheckF==0:
        applecheckF=1
        if beforsec!=13:
          applecheck(scanrangein,angleincrein,angleminin)
        else:
          fincheck=1
      else:
        if fincheck==1:
            applecheckF=0
            if applelist[7][2]==1:
              beforsec=sec
              sec=109
            else:
              beforsec=sec
              sec=21
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0

      #      rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            
            rospy.loginfo(sec)  #3,102

    elif sec==21:
      x=xlist[9]
      y=ylist[9]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=17
        gocheck=0
       # rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
             
        rospy.loginfo(sec)



      

    elif sec==23:
        #ここで12チェック　
        if applecheckF==0:
          applecheckF=1

          applecheck(scanrangein,angleincrein,angleminin)

        else:
          
          if fincheck==1:
            applecheckF=0
            if applelist[11][2]==1:
              beforsec=sec
              sec=112
            else:
              beforsec=sec
              sec=24
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0

        #    rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            rospy.loginfo(sec)  #3,102


    elif sec==112:
      x=applelist[11][4]
      y=applelist[11][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=30
        gocheck=0
    #    rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
        rospy.loginfo(sec)



    elif sec==24:
        #ここで13チェック　
        if applecheckF==0:
          applecheckF=1
          if beforsec!=23:
            applecheck(scanrangein,angleincrein,angleminin)
          else:
            fincheck=1
        else:
          
          if fincheck==1:
            applecheckF=0
            if applelist[12][2]==1:
              beforsec=sec
              sec=113
            else:
              beforsec=sec
              sec=25
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0

     #       rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            rospy.loginfo(sec)  #3,102

    elif sec==30:
        #ここで13チェック　
        if applecheckF==0:
          applecheckF=1

          applecheck(scanrangein,angleincrein,angleminin)

        else:
          
          if fincheck==1:
            applecheckF=0
            if applelist[12][2]==1:
              beforsec=sec
              sec=113
            else:
              beforsec=sec
              sec=25
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0

      #      rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            rospy.loginfo(sec)  #3,102



    elif sec==113:
      x=applelist[12][4]
      y=applelist[12][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=31
        gocheck=0
       # rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
        rospy.loginfo(sec)


    elif sec==25:
      x=xlist[6]
      y=ylist[6]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=26
        gocheck=0
       # rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
        rospy.loginfo(sec)



    elif sec==26:
        #ここで14チェック　
        if applecheckF==0:
          applecheckF=1

          applecheck(scanrangein,angleincrein,angleminin)

        else:
          
          if fincheck==1:
            applecheckF=0
            if applelist[13][2]==1:
              beforsec=sec
              sec=114
            else:
              beforsec=sec
              sec=27
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0

        #    rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            rospy.loginfo(sec)  #3,102


    elif sec==31:
      if (wn<math.pi/2):

        pub_msg1.angular.z= 1.0
        pub_msg1.linear.x=0.0

      else:
        beforsec=sec
        sec=26

   #     rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            
        rospy.loginfo(sec)


    elif sec==114:
      x=applelist[13][4]
      y=applelist[13][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=27
        gocheck=0
    #    rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
        rospy.loginfo(sec)


    elif sec==27:
      x=xlist[7]
      y=ylist[7]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=28
        gocheck=0
     #   rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
        rospy.loginfo(sec)





    elif sec==28:
      x=xlist[8]
      y=ylist[8]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=29
        gocheck=0
      #  rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
        rospy.loginfo(sec)


    elif sec==32:
      x=applelist[14][4]
      y=applelist[14][5]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=34
        gocheck=0
       # rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
        rospy.loginfo(sec)


    elif sec==33:
      x=applelist[14][0]
      y=applelist[14][1]
      pub_msg1=goto()
      if gocheck==1:
        beforsec=sec
        sec=34
        gocheck=0
    #    rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsec") 
         
        rospy.loginfo(sec)


      

    elif sec==29:
        #ここで15チェック　
        if applecheckF==0:
          applecheckF=1

          applecheck(scanrangein,angleincrein,angleminin)

        else:
          
          if fincheck==1:
            applecheckF=0
            if applelist[14][2]==1:
              beforsec=sec
              sec=32
            else:
              beforsec=sec
              sec=33
            rospy.loginfo("fincheck") 
            rospy.loginfo(fincheck)  #1

            fincheck = 0

    #        rospy.loginfo("seseccsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecsecssec") 
            rospy.loginfo(sec)  #3,102

    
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
  main_all()
