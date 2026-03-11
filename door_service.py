#!/usr/bin/env python
from ros_class_yoshizawa.srv import *
import rospy
import telnetlib
def open(req):
    mes="open_door {}".format(req)
    tn = telnetlib.Telnet("127.0.0.1", 18899)
    tn.write( mes.encode("ascii"))
    responseMessage = tn.read_until(b"\n").decode("ascii")
    tn.close()
    print ("open")
    return OpenDoorResponse(responseMessage)

def status(req):
    mes="door_status"
    tn = telnetlib.Telnet("127.0.0.1", 18899)
    tn.write( mes.encode("ascii"))
    responseMessage = tn.read_until(b"\n").decode("ascii")
    tn.close()
    print ("status")
    return DoorStatusResponse(float(responseMessage.strip()))

def doorservice():
     
    rospy.init_node('doorservice')
    rospy.loginfo("wait")
    s1 = rospy.Service('door_status', DoorStatus, status)
    s2 = rospy.Service('open_door', OpenDoor, open)
    rospy.spin()

if __name__ == "__main__":
    doorservice()



