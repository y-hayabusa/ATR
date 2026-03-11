#!/usr/bin/env python





import rospy

from std_msgs.msg import String

from std_srvs.srv import Empty, EmptyResponse



def start():
    global pub
    rospy.init_node('starttalk')
    rospy.loginfo("please talk konnichiwa")

    rospy.Subscriber("transcript", String, callback)
    pub=rospy.Publisher('in', String, queue_size=10)


    rospy.spin()



def callback(msg):
    global f
    utterance = msg.data

    #rospy.loginfo("utterance")
    #rospy.loginfo(utterance)

    if "こんにちは" in utterance:
        f=1
        rospy.loginfo(f)



    if ("ばいばい" in utterance)or("バイバイ" in utterance):
        pub.publish(msg)
        msg.data="今の会話内容をまとめてください"
        pub.publish(msg)

        f=0
        rospy.loginfo(f)




    if f==1:
        pub.publish(msg)





        
        




if __name__ == "__main__":
    f=0
    start()





