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
    print ("good2")
    return OpenDoorResponse(responseMessage)
def doorstatus():
     
    rospy.init_node('opendoor')
    s = rospy.Service('open_door', OpenDoor, open)
    print ("good1")
    rospy.spin()
if __name__ == "__main__":
    doorstatus()