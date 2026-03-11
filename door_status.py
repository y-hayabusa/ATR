#!/usr/bin/env python
from ros_class_yoshizawa.srv import *
import rospy
import telnetlib
def status(req):
    mes="door_status"
    tn = telnetlib.Telnet("127.0.0.1", 18899)
    tn.write( mes.encode("ascii"))
    responseMessage = tn.read_until(b"\n").decode("ascii")
    tn.close()
    print ("good2")
    return DoorStatusResponse(float(responseMessage.strip()))
def doorstatus():
     
    rospy.init_node('doorstatusshow')
    s = rospy.Service('door_status', DoorStatus, status)
    print ("good1")
    rospy.spin()
if __name__ == "__main__":
    doorstatus()