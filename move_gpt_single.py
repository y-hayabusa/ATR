#!/usr/bin/env python3


import rospy
import tf
import time
import copy
import json
import base64
import select
import uuid
import math
import sys


import numpy as np
import cv2


from cv_bridge import CvBridge
from sensor_msgs.msg import Image, CompressedImage
from nav_msgs.msg import OccupancyGrid
from geometry_msgs.msg import Twist
from geometry_msgs.msg import PoseWithCovarianceStamped


import openai



start_b64=None

IMAGE_TOPIC = ("usb_cam/image_raw", Image)  
#どっちか　ここ変更するだけでいい#############################################################################
#image_topic=("usb_cam/image_raw", Image, callback_usb)
#image_topic=("videofile/image_raw/compressed", CompressedImage, callback_video)
#image_topic=("/usb_4k/image_raw", Image, callback_usb)
#########################################################################################

MAP_TOPIC = "/map"
POSE_TOPIC = "/pose_6d"


MOVE_DURATION_SEC = 10.0
TURN_DURATION_SEC = 10.0
SIMILARITY_THRESHOLD = 0.85
view_angle = 2


x = y = z = None
image_np = None
grid = None
width = height = resolution = x0 = y0 = None


bridge = CvBridge()


nodes = {}
graph = {}
edge_visited = {}


cmd_vel_pub = None


stop = Twist()
stop.linear.x = 0.0
stop.angular.z = 0.0


front = Twist(); front.linear.x = 0.1; front.angular.z = 0.0
front_l = Twist(); front_l.linear.x = 0.1; front_l.angular.z = 0.05
front_r = Twist(); front_r.linear.x = 0.1; front_r.angular.z = -0.05
turn_l = Twist(); turn_l.linear.x = 0.1; turn_l.angular.z = 0.1
turn_r = Twist(); turn_r.linear.x = 0.1; turn_r.angular.z = -0.1
turn_l_here = Twist(); turn_l_here.linear.x = 0.0; turn_l_here.angular.z = 0.1
turn_r_here = Twist(); turn_r_here.linear.x = 0.0; turn_r_here.angular.z = -0.1





def encode_image_b64(cv_image):
    _, buffer = cv2.imencode('.jpg', cv_image)
    return base64.b64encode(buffer).decode('utf-8')


def call_openai_image_branches(image_b64):
    rospy.loginfo("call_openai_image_branches")
    #prompt = ( 
#        "あなたはロボットの前方カメラ画像を解析するAIです。\n"
#        "画像を見て、この地点から見える通路の分岐（branch）をすべて列挙してください。\n"
#        "出力は厳密なJSON形式のみで、次のフォーマットに従ってください。\n"
#        "{" + '"branches": ["straight","left","right"]' + "}\n"
#        "可能な方向の語は 'straight' (正面に続く通路), 'left' (左方向に通路), 'right' (右方向に通路), 'dead_end' (行き止まり) のいずれかです。\n"
#        "画像は後で与えられます。画像の中の通路入口（幅があり進入可能な領域）を 'branches' に含めてください。\n"
#    )
    prompt = (
"""
あなたは移動ロボットのための視覚シーン解析AIです。
人物については特定せずに、画像内の通路について以下の点を説明してください
この画像は高さ1.0 mに取り付けられ、垂直画角90度です。

画像内に存在する**通路（Corridor）をすべて検出してください。

各通路の情報を次の形式でJSON出力してください。

出力は必ず純粋なJSON配列のみで、説明文や注釈を含めてはいけません。

例:
{"path":[
  {
    "id": 1,
    "direction": "straight"
  },
  {
    "id": 2,
    "direction": "left"
  }
]}

補足:
direction は中心線が主に向かう方向を "left", "right", "straight" のいずれかで表してください。

通路が検出できない場合は{"path":[]}を出力してください。

        """
    )
    for attempt in range(10):
        try:
            res = openai.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "あなたは画像解析AIです。"},
                    {"role": "user", "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
                    ]}
                ],
                temperature=0.0,
                max_tokens=300
            )
            text = res.choices[0].message.content
            start = text.find('{')
            end = text.rfind('}')
            if start == -1 or end == -1:
                rospy.loginfo("GPT did not return JSON object for branches. retry")

    #            return []
                continue
            json_text = text[start:end+1]
            parsed = json.loads(json_text)#{'path': [{'id': 1, 'direction': 'straight'}]}とか{'path': []}

            if 'path' in parsed and isinstance(parsed['path'], list):
                if len(parsed["path"])==0:#"{" + '"branches": ["straight","left","right"]' + "}\n"
                    parsed={"branches": ["dead_end"]}
                else:
                    branche=[]
                    for i in parsed["path"]:
                        branche.append(i["direction"])
                    parsed={"branches": branche}



            if 'branches' in parsed and isinstance(parsed['branches'], list):
                dirs = []
                for d in parsed['branches']:
                    ds = d.lower().strip()
                    if ds in ('straight','left','right','dead_end'):
                        dirs.append(ds)
                rospy.loginfo(dirs)
                return dirs
            else:
                rospy.loginfo("output_null retry")
                continue
                #return []
        except Exception as e:
            rospy.logwarn(f"call_openai_image_branches error: {e}")
            #return []
    rospy.logwarn("call_openai_image_branches: max retries exceeded. Fallback to 'straight'.")
    return None
#    return ["straight"]
    

def call_openai_image(image,prompt):
    res = openai.chat.completions.create(
    model="gpt-4o",
    messages = [
        {"role": "system", "content": "あなたは画像解析AIです。"},
        {"role": "user", "content": [
            {"type": "text", "text": prompt}, 
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image}"}}
        ]}
    ],
            temperature=0.0
            )

    return res.choices[0].message.content.splitlines()

def call_openai_str(prompt):
    res = openai.chat.completions.create(
    model="gpt-4o",
    messages = [
        {"role": "system", "content": "あなたは文章理解AIです。"},
        {"role": "user", "content": [ {"type": "text", "text": prompt}]}
    ],
    temperature=0.0
    )

    return res.choices[0].message.content.splitlines()

def call_openai_image_move(image,st):
    rospy.loginfo("call_openai_image_move")
    prompt=st+"通路は画像のどの方向へ続いていますか。正面、やや左、やや右、真左、真右のどれですか。"
    for attempt in range(10):
        try:
            res=call_openai_image(image,prompt)[0]
        #print(res)

            prompt="以下の二重鍵括弧内の文に「正面」、「やや左」、「やや右」、「真左」、「真右」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「正面」の場合は1、「やや左」の場合は2、「やや右」の場合は3、「真左」の場合は4、「真右」の場合は5を出力してください。「「"+res+"」」"
    
        except Exception as e:
            rospy.logwarn(f"call_openai_image retry {attempt+1}/{10}: {e}")
            continue
        
        try:
            res=call_openai_str(prompt)
            output=int(res[0])
            rospy.loginfo(output)
            return output
        except Exception as e:
            rospy.logwarn(f"call_openai_image_move retry {attempt+1}/{10}: {e}")
    rospy.logwarn("call_openai_image_move: max retries exceeded. Fallback to 'forward'.")
    return 1   # 1 = 正面（move_forward）

    




def call_openai_same_location(b64_a, b64_b, mode="default"):
    rospy.loginfo("call_openai_same_location,"+mode)
    # mode: "default" or "junction" (slightly different prompt wording if desired)
    if mode == "junction":
        system = "あなたは視覚的ジャンクション（分岐点）の同一性判定AIです。"
        user_prompt = (
            "以下の2つの画像が同じ分岐点（junction）を表している可能性が高いか判定してください。\n"
            "厳密なJSONのみで出力してください:\n"
            "{\"same_location\": true/false, \"confidence\": 数値, \"reason\": \"説明\"}\n"
        )
    else:
        system = "あなたは視覚シーンの同一性を判定するAIです。"
        user_prompt = (
            "以下の2つの画像が同じ場所から撮影された可能性が高いかを判定してください。\n"
            "厳密なJSONのみで出力してください:\n"
            "{\"same_location\": true/false, \"confidence\": 数値, \"reason\": \"説明\"}\n"
        )
    for attempt in range(10):
        try:
            res = openai.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": [
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_a}"}},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_b}"}},
                        {"type": "text", "text": user_prompt}
                    ]}
                ],
                temperature=0.0,
                max_tokens=200
            )
            text = res.choices[0].message.content
            start = text.find('{')
            end = text.rfind('}')
            if start == -1 or end == -1:
                rospy.loginfo("output err")
                #return False, 0.0
                continue
            parsed = json.loads(text[start:end+1])
            same = parsed.get('same_location', False)
            conf = parsed.get('confidence', 0.0)
            # normalize confidence to float
            try:
                conf = float(conf)
            except Exception:
                conf = 0.0
                rospy.logwarn("float err")
                continue
            rospy.loginfo(bool(same), conf)
            return bool(same), conf
        except Exception as e:
            rospy.logwarn(f"call_openai_same_location error: {e}")
            #return False, 0.0
            continue
    rospy.logwarn("call_openai_same_location: max retries exceeded. Fallback to 'forward'.")
    return False, 0.0

def gpt_is_still_in_junction(image_b64):
    rospy.loginfo("gpt_is_still_in_junction")
    """
    Returns True if GPT judges the current image as still 'inside the junction area'.
    Returns False if GPT says the robot has 'entered the straight corridor'.
    """

    prompt = """
あなたは移動ロボットのための視覚シーン解析AIです。
以下の画像について判定してください。

質問：
- ロボットはまだ “分岐の中央” にいますか？
- それとも、指定方向の通路を抜けて、直線の通路内部にいますか？

出力形式：
{
  "in_junction": true  # or false
}

条件：
- 必ず JSON のみを返す
"""
    for attempt in range(10):

        resp = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "user", "content": [
                    {"type": "text", "text": prompt},
            #        {"type": "image_url", "image_url": f"data:image/jpeg;base64,{image_b64}"}
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
                ]}
            ],
            temperature=0.0,
            max_tokens=200
        )

        try:
            data = json.loads(resp.choices[0].message.content)
            return bool(data.get("in_junction", False))
        except:
            rospy.logwarn("retry")
    rospy.logwarn("gpt_is_still_in_junction: max retries exceeded. Fallback to 'True'.")
    return True

def gpt_direction_adjust(image_b64, chosen_branch):
    rospy.loginfo("gpt_direction_adjust")
    """
    GPT に「選択した通路（chosen_branch）へ進むための方向指示」を返させる。
    
    chosen_branch: 'left' / 'right' / 'straight'

    戻り値の例:
       "forward"
       "forward_left"
       "forward_right"
       "rotate_left"
       "rotate_right"
    """

    prompt = f"""
あなたは移動ロボットのための視覚シーン解析AIです。

ロボットは現在、分岐の出口へ向かって移動中です。
目的の通路は「{chosen_branch}」方向です。

画像から判断して、ロボットが目的の通路へ向かうためには
どの行動をすべきですか？

以下のいずれか１つを JSON で返してください：

- "forward"            : そのまま前へ進む
- "forward_left"       : やや左へ進む
- "forward_right"      : やや右へ進む
- "rotate_left"        : その場で左へ旋回
- "rotate_right"       : その場で右へ旋回

出力例:
{"action": "forward_left"}

注意：
- 必ず JSON のみを返してください
"""
    for attempt in range(10):
        resp = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "user", "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url",
                    "image_url": f"data:image/jpeg;base64,{image_b64}"}
                ]}
            ],
                temperature=0.0,
                max_tokens=200
        )

        try:
            data = json.loads(resp.choices[0].message.content)
            return data.get("action", "forward")
        except:
            rospy.logwarn("retyr")
    rospy.logwarn("gpt_direction_adjust: max retries exceeded. Fallback to 'forward'.")
    return "forward"      # セーフティ


same_location_cache = {}
junction_same_cache = {}

def _cache_key(a, b):
    return tuple(sorted((a[:200], b[:200])))

def gpt_same_location_cached(b64_a, b64_b):
    k = _cache_key(b64_a, b64_b)
    if k in same_location_cache:
        return same_location_cache[k]
    same, conf = call_openai_same_location(b64_a, b64_b, mode="default")
    same_location_cache[k] = (same, conf)
    return same, conf

def gpt_junction_same_location_cached(b64_a, b64_b):
    k = _cache_key(b64_a, b64_b)
    if k in junction_same_cache:
        return junction_same_cache[k]
    same, conf = call_openai_same_location(b64_a, b64_b, mode="junction")
    junction_same_cache[k] = (same, conf)
    return same, conf




def create_node_from_view(cv_image, pose=None, is_junction=False, branches=None):
    rospy.loginfo("create_node_from_view")
    node_id = str(uuid.uuid4())
    nodes[node_id] = {
        'repr_image_b64': encode_image_b64(cv_image),
        'pose': pose,
        'is_junction': is_junction,
        'branch_signature': sorted(branches) if branches is not None else []
    }
    graph[node_id] = []
    return node_id


def add_edge(from_id, to_id, direction):
    if from_id not in graph:
        graph[from_id] = []
    for (n,d) in graph[from_id]:
        if n == to_id and d == direction:
            return
    graph[from_id].append((to_id, direction))

# ------------------ Movement helper ------------------

def input_wait(comment):
    rospy.loginfo(comment + " -- enterで1秒後に開始", end="", flush=True)
    while not rospy.is_shutdown():
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            _ = sys.stdin.readline()
            rospy.loginfo("キー入力検出、開始")
            break
    rospy.sleep(1.0)

#def input_wait_y_n(comment):
#    rospy.loginfo(comment + " -- yかn入力で1秒後に開始", end="", flush=True)
#    while not rospy.is_shutdown():
#        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
#        if rlist:
#            input = sys.stdin.readline()
#            rospy.loginfo("キー入力検出、開始")
#            break
#    rospy.sleep(1.0)
#    return input

def input_wait_y_n(comment, timeout=None, default='y'):
    """
    コメントを表示して標準入力で 'y' か 'n' を待つ。
    - timeout: 秒（float）。None の場合は無制限に待つ。
    - default: タイムアウト時の戻り値（'y' or 'n'）。
    戻り値は常に小文字の文字列（例: 'y' または 'n'）です。
    """
    rospy.loginfo(comment + " -- yかn入力で1秒後に開始", end="", flush=True)
    resp = None
    start_time = rospy.Time.now()
    while not rospy.is_shutdown():
        # タイムアウトのチェック（指定があれば）
        if timeout is not None and (rospy.Time.now() - start_time).to_sec() > timeout:
            rospy.loginfo("input_wait_y_n: timeout")
            break

        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            line = sys.stdin.readline()
            rospy.loginfo("キー入力検出、開始")
            if line is None:
                resp = None
            else:
                resp = line.strip().lower()  # 改行除去 + 小文字化
            break

    rospy.sleep(1.0)

    if not resp:
        # 空入力やタイムアウト時は default を返す（正規化）
        return default.lower()

    # 先頭文字だけ使う（ユーザーが "yes" や "no" を入れても動作する）
    return resp[0]



def move(to, duration):
    input_wait("移動実行"+str(to)+str(duration))
    start_time = rospy.Time.now()
    cmd_vel_pub.publish(to)
    stop_flag = False
    stop_time = None

    while not rospy.is_shutdown():
        if rospy.Time.now() - start_time > rospy.Duration(duration):
            rospy.loginfo("move: duration elapsed")
            break
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            _ = sys.stdin.readline()
            rospy.loginfo("move: interrupted by key")
            cmd_vel_pub.publish(stop)
            stop_flag = True
            stop_time = rospy.Time.now()
            break
        rospy.sleep(0.05)

    if stop_flag:
        rospy.sleep(1.0)
        rospy.loginfo("move: waiting for resume (press enter)")
        while not rospy.is_shutdown():
            rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
            if rlist:
                _ = sys.stdin.readline()
                rospy.loginfo("move: resumed")
                break
            rospy.sleep(0.05)
        remaining = duration - (stop_time - start_time).to_sec()
        if remaining > 0:
            cmd_vel_pub.publish(to)
            rospy.sleep(remaining)

    rospy.loginfo("stop move")
    cmd_vel_pub.publish(stop)

# Convenience wrappers

def move_forward(duration=MOVE_DURATION_SEC):
    move(front, duration)

def move_forward_left(duration=MOVE_DURATION_SEC):
    move(front_l, duration)

def move_forward_right(duration=MOVE_DURATION_SEC):
    move(front_r, duration)

def rotate_left(duration=TURN_DURATION_SEC):
    move(turn_l, duration)

def rotate_right(duration=TURN_DURATION_SEC):
    move(turn_r, duration)

def rotate(deg):
    if deg >=0:
        move(turn_l_here, deg*10)
    else:
        move(turn_r_here, -deg*10)


def execute_direction(direction,branches,image):
    rospy.loginfo("execute_direction")
    branche_num=[]
    for i in branches:
        if i =='straight':
            branche_num.append(0)
        elif i =='left':
            branche_num.append(-1)
        elif i =='right':
            branche_num.append(1)
        else:
            rospy.loginfo("not straight or left or right")

    if direction =='straight':
        direction_num=0
    elif direction =='left':
        direction_num=-1
    elif direction =='right':
        direction_num=1
    elif direction=="dead_end":
        direction_num=2
    else:
        rospy.logwarn(f"Unknown direction: {direction}")
    rospy.loginfo(f"Executing direction: {direction}")
    move_num=0
    if len(branches)==1:
        if direction == 'dead_end':
            move_num=6
            rospy.loginfo("Dead end - will not move forward")
        else:
            move_num=call_openai_image_move(image,"")
    elif len(branches)==2:
        if direction_num==max(branche_num):
            move_num=call_openai_image_move(image,"右側の")
        else:
            move_num=call_openai_image_move(image,"左側の")
    elif len(branches)==3:
        if direction =='straight':
            move_num=call_openai_image_move(image,"真ん中の")
        elif direction =='left':
            move_num=call_openai_image_move(image,"左側の")
        elif direction =='right':
            move_num=call_openai_image_move(image,"右側の")
    if move_num==0:
        rospy.loginfo("cant decide move")
        return False
    elif move_num==1:
        move_forward()
        return True
    elif move_num==2:
        move_forward_left()
        return True
    elif move_num==3:
        move_forward_right()
        return True
    elif move_num==4:
        rotate_left()
        return True
    elif move_num==5:
        rotate_right()
        return True
    else:
        rospy.loginfo("deadend")
        return False
    


def normalize_angle(angle):
    """角度を [-pi, pi] に正規化"""
    return math.atan2(math.sin(angle), math.cos(angle))


#def exists_similar_node_between(x1, y1, x2, y2, nodes):
def exists_similar_node_between(x1, y1, x2, y2):   
    """
    線分 (x1,y1)-(x2,y2) に対して条件を満たすノードが存在すれば
    その node_id を返す。なければ None。
    """

    # 線分ベクトル
    vx = x2 - x1
    vy = y2 - y1
    seg_len2 = vx * vx + vy * vy
    if seg_len2 == 0:
        return None

    seg_len = math.sqrt(seg_len2)
    seg_theta = math.atan2(vy, vx)   # 線分方向（ラジアン）

    for node_id, info in nodes.items():
        pose = info.get("pose")
        if pose is None:
            continue

        xn, yn, theta_n = pose


        px = xn - x1
        py = yn - y1
        proj = (px * vx + py * vy) / seg_len2

        if proj < 0.0 or proj > 1.0:
            continue  # 線分範囲外

        dist = abs(px * vy - py * vx) / seg_len
        if dist > 10.0:
            continue

        dtheta = abs(normalize_angle(theta_n - seg_theta))

        if not (dtheta <= math.radians(30) or
                dtheta >= math.radians(150)):
            continue

        # すべて満たした
        return node_id

    return None


#探索
def dfs_explore(start_node_id,start_b64):
#    stack = [(start_node_id, None, iter([]))]
    stack = [(start_node_id, None, None)]
    # Precompute junction candidates list helper
    def junction_candidates():
        return [nid for nid, info in nodes.items() if info.get('is_junction')]

    while stack and not rospy.is_shutdown():
        rospy.loginfo("start while")
        node_id, parent_id, dirs_iter = stack[-1]
        rospy.loginfo((node_id, parent_id, dirs_iter))

#        if dirs_iter is None or getattr(dirs_iter, '__len__', None) == 0:
        if dirs_iter is None:
#            repr_b64 = nodes[node_id]['repr_image_b64']
#            rospy.loginfo(f"Querying GPT for branches at node {node_id}")
#            branches = call_openai_image_branches(repr_b64)
#            if start_b64==repr_b64:
#                x=True
#            else:
#                x=False
#            print(x)
#            nodes.setdefault(node_id, {})
#            nodes[node_id]['branch_signature'] = sorted(branches)
#            branches = list(dict.fromkeys(branches))
            repr_b64 = nodes[node_id]['repr_image_b64']

    
            if 'branch_signature' not in nodes[node_id]:
                branches = call_openai_image_branches(repr_b64)
                if branches==None:
                    rospy.loginfo("image_wait_before_move")
                    rospy.wait_for_message(*(IMAGE_TOPIC[:2]))
                    if image_np is None:
                        rospy.logwarn("No image after mistake call_opeai")
                        continue
                    new_image = copy.deepcopy(image_np)
                    new_b64 = encode_image_b64(new_image)
                    branches = call_openai_image_branches(new_b64)
                    if branches==None:
                        branches=["straight"]

                nodes[node_id]['branch_signature'] = sorted(branches)
            else:
                branches = nodes[node_id]['branch_signature']
            if 'dead_end' in branches and len(branches) > 1:
                branches = [b for b in branches if b != 'dead_end']

            unexplored = []
            for b in branches:
                key = (node_id, b)
                if key not in edge_visited:
                    unexplored.append(b)
            stack[-1] = (node_id, parent_id, iter(unexplored))
            dirs_iter = stack[-1][2]
        else:

            repr_b64 = nodes[node_id]['repr_image_b64']

    
            if 'branch_signature' not in nodes[node_id]:
                branches = call_openai_image_branches(repr_b64)
                if branches==None:
                    rospy.loginfo("image_wait_before_move")
                    rospy.wait_for_message(*(IMAGE_TOPIC[:2]))
                    if image_np is None:
                        rospy.logwarn("No image after mistake call_opeai")
                        continue
                    new_image = copy.deepcopy(image_np)
                    new_b64 = encode_image_b64(new_image)
                    branches = call_openai_image_branches(new_b64)
                    if branches==None:
                        branches=["straight"]
                nodes[node_id]['branch_signature'] = sorted(branches)
            else:
                branches = nodes[node_id]['branch_signature']



#        try:
#            direction = next(dirs_iter)
#        except StopIteration:
#            rospy.loginfo(f"All directions explored for node {node_id}. Backtracking.")
#            stack.pop()
#            if parent_id is not None:
#                rospy.loginfo("Backtracking: rotate 180 and move")
#                rotate_left(); rotate_left()
#                move_forward()
#                rotate_left(); rotate_left()
#            continue
        if input_wait_y_n("探索を続けますか。nならバックトラック")=="n":
            dirs_iter=iter([])

        try:
            direction = next(dirs_iter)

        except StopIteration:
            # べての方向を探索し終えたので、親に戻る
            rospy.loginfo(f"All directions explored for node {node_id}. Backtracking.")

            stack.pop()

            if parent_id is not None:

                parent_node = nodes[parent_id]["pose"]
                current_node = nodes[node_id]["pose"]

   
                cx, cy = current_node[0], current_node[1]
                cyaw = current_node[2]

         
                px, py = parent_node[0], parent_node[1]

    
                target_angle = math.atan2(py - cy, px - cx)

    
                diff_angle = math.atan2(math.sin(target_angle - cyaw),
                                        math.cos(target_angle - cyaw))

                rospy.loginfo(f"Backtracking: rotating {diff_angle} rad toward parent node")

                rotate(diff_angle)

 
                dist = math.sqrt((px - cx)**2 + (py - cy)**2)
                rospy.loginfo(f"Backtracking: moving forward {dist} m")

                move_forward(dist*10)

                # 親ノードの向きに合わせる
                final_diff = math.atan2(math.sin(parent_node[2] - target_angle),
                                        math.cos(parent_node[2] - target_angle))

                rospy.loginfo(f"Aligning to parent's yaw {parent_node[2]}")

                rotate(final_diff)

            continue






        if edge_visited.get((node_id, direction), False):
            rospy.loginfo(f"Direction {direction} from {node_id} already visited. Skipping.")
            continue

        edge_visited[(node_id, direction)] = True

        # Execute movement and capture
        rospy.loginfo("image_wait_before_move")
        rospy.wait_for_message(*(IMAGE_TOPIC[:2]))
        if image_np is None:
            rospy.logwarn("No image after moving - skipping branch")
            continue
        current_b64 = encode_image_b64(image_np)
        dead=execute_direction(direction,branches,current_b64)
        rospy.loginfo("行き止まりじゃなかったので行動した"+str(dead))
        input_wait("回復行動取っていい")
        if dead==True:#移動済み
############################################
        # Execute movement and capture
#        execute_direction(direction, branches, repr_b64)
            if len(branches)>=2:

                while True:
                    # 最新画像を取得
                    rospy.loginfo("image_wait_check_exit")
                    rospy.wait_for_message(*(IMAGE_TOPIC[:2]))
                    if image_np is None:
                        rospy.logwarn("No image after moving - skipping branch")
                        break

                    temp_b64 = encode_image_b64(image_np)

          
                    still = gpt_is_still_in_junction(temp_b64)
                    rospy.loginfo(f"GPT: still_in_junction={still}")

                    if not still:
                        rospy.loginfo("Exited junction. Stopping forward-movement loop.")
                        break

        #           same, conf = call_openai_same_location(current_b64, temp_b64, mode="junction")

        #            if not same or conf <= 0.70:
        #                rospy.loginfo("other junction. Stopping forward-movement loop.")
        #                break

       

                    path_num=call_openai_image_move(temp_b64,str(direction)+"方向への")
                    if path_num==0:
                        move_forward()
                    elif path_num==1:
                        move_forward()
                    elif path_num==2:
                        move_forward_left()
                    elif path_num==3:
                        move_forward_right()
                    elif path_num==4:
                        rotate_left()
                    elif path_num==5:
                        rotate_right()
                    else:
                        move_forward()   
                    rospy.loginfo("分岐内だったので移動して、移動が終了。")
                    input_wait("回復行動取っていい")

                

  
            new_image = copy.deepcopy(image_np)
            new_b64 = encode_image_b64(new_image)

    ############################################


            # 1) Try to match any existing node (general same-location)
            same_node_id = None
    #        for nid, info in nodes.items():
    #            ref_b64 = info['repr_image_b64']
    #            same, conf = gpt_same_location_cached(new_b64, ref_b64)
    #            rospy.loginfo(f"GPT場所判定: node={nid} same={same} conf={conf}")
    #            if same and conf > 0.75:
    #                same_node_id = nid
    #                break

            # 2) Junction-level matching if origin looks like a junction
    #        origin_branches = nodes.get(node_id, {}).get('branch_signature', [])
            new_node_id = None
    #        if len(origin_branches) >= 2:
    #            rospy.loginfo(f"Origin node {node_id} has branch_signature={origin_branches}; trying to match existing junctions")
    #            for jn in junction_candidates():
    #                ref_b64 = nodes[jn]['repr_image_b64']
    #                same, conf = gpt_junction_same_location_cached(new_b64, ref_b64)
    #                rospy.loginfo(f"Comparing to junction {jn}: same={same} conf={conf}")
    #                if same and conf > 0.70:
    #                    rospy.loginfo(f"Reusing existing junction node {jn} for this branch")
    #                    new_node_id = jn
    #                    break
    #            if new_node_id is None:
    #                rospy.loginfo("No existing junction matched; will create a new junction node")

            xb, yb, _ =nodes[node_id]["pose"]
            nid = exists_similar_node_between(xb, yb ,x, y)

            if nid is not None:
                rospy.loginfo(f"既存ノード {nid} を再利用")
                new_branches = call_openai_image_branches(new_b64)

                if new_branches==None:
                    rospy.loginfo("image_wait_before_move")
                    rospy.wait_for_message(*(IMAGE_TOPIC[:2]))
                    if image_np is None:
                        rospy.logwarn("No image after mistake call_opeai")
                        continue
                    new_image = copy.deepcopy(image_np)
                    new_b64 = encode_image_b64(new_image)
                    new_branches = call_openai_image_branches(new_b64)
                    if new_branches==None:
                        new_branches=["straight"]

                is_junc = len(new_branches) >= 2
                new_node_id = create_node_from_view(new_image, pose=(x,y,z), is_junction=is_junc, branches=new_branches)
                add_edge(node_id, new_node_id, direction)
                add_edge(new_node_id, node_id, 'back')

                add_edge(new_node_id, nid, direction)
                add_edge(nid, new_node_id, 'back')
                rospy.loginfo(f"[DFS] Node {nid} is EXISTING — do NOT descend.")
                stack.append((new_node_id, node_id, iter([])))
                continue

            else:
                rospy.loginfo("新規ノード作成")



            # 3) Decide final node
            created_new_node=False
            if new_node_id is None:
                if same_node_id is not None:
                    new_node_id = same_node_id
                else:
                    created_new_node = True
                    # create node (mark as junction if its branches >=2)
                    new_branches = call_openai_image_branches(new_b64)


                    if new_branches==None:
                        rospy.loginfo("image_wait_before_move")
                        rospy.wait_for_message(*(IMAGE_TOPIC[:2]))
                        if image_np is None:
                            rospy.logwarn("No image after mistake call_opeai")
                            continue
                        new_image = copy.deepcopy(image_np)
                        new_b64 = encode_image_b64(new_image)
                        new_branches = call_openai_image_branches(new_b64)
                        if new_branches==None:
                            new_branches=["straight"]

                    is_junc = len(new_branches) >= 2
                    new_node_id = create_node_from_view(new_image, pose=(x,y,z), is_junction=is_junc, branches=new_branches)
            else:
                # reused junction node
                pass

            add_edge(node_id, new_node_id, direction)
            add_edge(new_node_id, node_id, 'back')

            rospy.loginfo(f"Discovered node {new_node_id} from {node_id} via {direction}")

            if created_new_node:
                rospy.loginfo(f"[DFS] Descend into NEW node {new_node_id}")
                stack.append((new_node_id, node_id, None))
            else:
                rospy.loginfo(f"[DFS] Node {new_node_id} is EXISTING — do NOT descend.")
        else:#行き止まりで移動できず
            continue


    rospy.loginfo("DFS exploration complete")

# ------------------ ROS callbacks ------------------

def callback_pose(msg):
    global x, y, z
    x = msg.pose.pose.position.x
    y = msg.pose.pose.position.y
    q = (msg.pose.pose.orientation.x, msg.pose.pose.orientation.y, msg.pose.pose.orientation.z, msg.pose.pose.orientation.w)
    z = tf.transformations.euler_from_quaternion(q)[2]


def callback_usb(msg):
    global image_np
    try:
        image_np = bridge.imgmsg_to_cv2(msg, "bgr8")
    except Exception as e:
        rospy.logerr(f"cv_bridge error: {e}")


def callback_video(msg):
    global image_np
    np_arr = np.fromstring(msg.data, np.uint8)
#    np_arr = np.frombuffer(msg.data, dtype=np.uint8)
    image_np = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)


def callback_map(msg):
    global grid, width, height, resolution, x0, y0
    data = np.array(msg.data, dtype=np.int8)
    grid = data.reshape((msg.info.height, msg.info.width))

    width = msg.info.width
    height = msg.info.height
    resolution = msg.info.resolution
    x0 = msg.info.origin.position.x
    y0 = msg.info.origin.position.y

# ------------------ Main execution ------------------

def main():
    global cmd_vel_pub

    rospy.init_node('dfs_topo_mapping')

    rospy.Subscriber(POSE_TOPIC, PoseWithCovarianceStamped, callback_pose)
    if IMAGE_TOPIC[1] == Image:
        rospy.Subscriber(IMAGE_TOPIC[0], Image, callback_usb)
    else:
        rospy.Subscriber(IMAGE_TOPIC[0], CompressedImage, callback_video)

    rospy.Subscriber(MAP_TOPIC, OccupancyGrid, callback_map)

    cmd_vel_pub = rospy.Publisher('/mul_vel_safe', Twist, queue_size=1)

    rospy.loginfo("Waiting for initial messages...")
    rospy.wait_for_message(POSE_TOPIC, PoseWithCovarianceStamped)
    rospy.wait_for_message(IMAGE_TOPIC[0], IMAGE_TOPIC[1])
    rospy.wait_for_message(MAP_TOPIC, OccupancyGrid)

    rospy.loginfo("Initial data ready. Creating start node from current view.")

    start_image = copy.deepcopy(image_np)
    # detect branches for start
    start_b64 = encode_image_b64(start_image)
    start_branches = call_openai_image_branches(start_b64)


    if start_branches==None:
        rospy.loginfo("image_wait_before_move")
        rospy.wait_for_message(*(IMAGE_TOPIC[:2]))
        if image_np is None:
            rospy.logwarn("No image after mistake call_opeai")
        new_image = copy.deepcopy(image_np)
        new_b64 = encode_image_b64(new_image)
        start_branches = call_openai_image_branches(new_b64)
        if start_branches==None:
            start_branches=["straight"]

    start_is_junc = len(start_branches) >= 2
    start_node = create_node_from_view(start_image, pose=(x,y,z), is_junction=start_is_junc, branches=start_branches)

    rospy.loginfo(f"Start node: {start_node}")

    dfs_explore(start_node,start_b64)

    rospy.loginfo("fin dfs")

    out = {
        'nodes': {nid: {'pose': nodes[nid]['pose'], 'repr_image_b64': nodes[nid]['repr_image_b64'], 'is_junction': nodes[nid].get('is_junction', False), 'branch_signature': nodes[nid].get('branch_signature', [])} for nid in nodes},
        'graph': {nid: [{'to': t, 'dir': d} for (t,d) in graph[nid]] for nid in graph}
    }

    with open('./topo_map.json', 'w') as f:
        json.dump(out, f)

    rospy.loginfo('Saved topo_map to ./topo_map.json')


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass


"""

論文で

空間をグリッド

グリッドに対してノードを作成

ルートパースペクティブに従ったアクションができるノード

範囲外になるノード

理想は広場ノードも欲しい

三次元のグリッドからノーが必要なグリッドを特定

ドアをくぐるとかもノード



その画像でアクションが可能か確認

直進できるを繰り返す

分かれ道チェックで、消えたら直前をアクションノード


突き当りなら、分かれ道で未探索ノードに戻って


見える向きで新しいノードができる


スターとノードは作っていい



まずはアルゴリズム相談

定義について

と帰りで、


カードキーステラ先生、

橘さん11-15時カードキーの使い方





ぽけっとわいふぁいの容量
50G以内なら？ 無問題



有線でつないで確認


ソフトイーサつないだら遅い？ 遅くなった


グーグルのipアドレスを調べる
ねーむあどれすが遅い？ソフトイーサで両方ダメっぽい
ping 142.250.194.206
ping google.com



pc有線で早くなるかも


周りの影響で遅くなる


ソフバン事故サイト？

"""





"""

グリッドで定義することで、
グリッド上の点全部

曲がり角はノードは小さく


通路なら周囲チェックする


グリッドチェック
突き当り
範囲外
ドアとか
えすか



トポロジカルマップ無限になる


見え方が変わる

分岐になる、かいだんとかのアクション

"""


"""
まず道案内をするためのルートパースペクティブを獲得したい
そのために、ルートパースペクティブで使用するトポロジカルマップを作成する

ある範囲が制限された空間に対し、
このトポロジカルマップでは、何らかのアクションが必要になる点(分岐や、とびら、階段などがある点)、マップ制限の端、行き止まりをノードとする。

できれば広場ノードも作成できればいいな


具体的な作成方法としては、空間範囲内をグリッドとし、グリッド上のすべての点で、上記の条件に基づきノードであるかを判断する。

隣接グリッドに同様のノードが生成される場合は、マージを行い重複したノードの存在を防ぐ。
この時最新の観測グリッドをノードの位置として更新する

特に通路上の点では、通路の方向ごとに識別を行い、それぞれの結果に対してマージを行う

広場は十分に広く、どこまでが広場の範囲か理解したいため、広場ノードに対してマージは行わない


ーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーー


本研究では，道案内を行うために必要なルートパースペクティブを獲得することを目的とする。そのための表現として，対象環境をトポロジカルマップとして構築する手法を提案する。

対象とする環境は，あらかじめ空間範囲が制限された屋内空間である。トポロジカルマップにおいては，移動や判断において何らかの行動選択が必要となる地点をノードとして定義する。具体的には，通路の分岐点，扉や階段などの構造的要素が存在する地点，環境の境界に相当するマップ端，および行き止まりをノードとする。加えて，十分に広い空間については広場ノードとして表現することを検討する。

トポロジカルマップの構築にあたっては，対象空間を一定解像度のグリッドに分割し，グリッド上の各点について，上述の条件に基づきノードに該当するかを判定する。隣接するグリッドにおいて同一条件に基づくノードが生成された場合には，これらをマージすることで重複したノードの生成を防ぐ。この際，ノードの位置は最新に観測されたグリッド位置へと更新する。

特に通路上の地点においては，通路の進行方向ごとに識別を行い，方向ごとに得られた結果に対してノードのマージ処理を適用する。一方で，広場は空間的に十分な広がりを持ち，その範囲を把握すること自体が重要であるため，広場ノードに対してはマージ処理を行わない。



ーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーー

道案内を行うために必要なルートパースペクティブを獲得することを目的とする。
そのための表現として、対象環境をトポロジカルマップとして構築する。

範囲が制限された空間を対象とし、トポロジカルマップにおいては、移動や判断において何らかの行動選択が必要となる地点をノードとして定義する。
具体的には、通路の分岐点、扉や階段などの単なる移動とは異なる行動を必要とする地点、環境の境界に相当するマップ端、さらに行き止まりをノードとする。
また、十分に広い空間については広場ノードとして表現することを検討する。

トポロジカルマップの構築においては、対象空間をグリッドに分割し、グリッド上の各点について、上の条件に基づきノードに該当するかを判定する。
隣接するグリッドにおいて同一条件に基づくノードが生成された場合、これらをマージすることで重複したノードの生成を防ぐ。
この時、ノードの位置は最後に観測されたグリッド位置へと更新される。

特に通路上の地点においては、通路の進行方向ごとに識別を行い、方向ごとに得られた結果に対してノードのマージ処理を適用する。
一方、広場は空間的に十分な広がりを持ち、その範囲を把握することが必要であるため、広場ノードに対してはマージ処理を行わない。

"""




rostopic pub /tos_message std_msgs/String "data: 'DRIVETOPOINT 10615 2536'"
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
publishing and latching message. Press ctrl-C to terminate



rostopic echo /tos_message
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
invalid ROS_IP (must be a valid IPv4 or IPv6 address)
data: "LOCALIZATION_ERROR RESET"
---
data: "LOCALIZATION_ERROR WARNING"
---
data: "LOCALIZATION_ERROR RESET"
---
data: "LOCALIZATION_ERROR WARNING"
---
data: "LOCALIZATION_ERROR RESET"
---




比率１６：９


対角がレンズ：90°/78°/65°
水平82°




"""

道案内を行うにはルートパースペクティブが必要である。
そのための準備としてトポロジカルマップの構築とルートメモリの獲得を行う。

トポロジカルマップの構築では、環境内のグリッドマップ(現状 1m の大きさ)をロボット
が移動しながら探索し、ノードの中心となるグリッドの検出を行う。また、探索を行う範
囲は事前に定義し、その範囲内でグリッドの探索を行う。各グリッドの探索中の状況（未観測、 観測
完了など）はグリッド中に記載しながら探索を進める。

各ノードは、ルートパースペクティブ内のアクションに対応付けられるポイントであり、
VLM を通じて判定を行う。対象となるアクションは、以下の通りとなる。
- 分かれ道: 曲がる・道を選ぶというアクションに対応
- 行き止まり、エスカレータ、扉等: 探索範囲外および障害物センサ（移動不能）によっ
て判定される。止まる、上に上がる、外に出るといったアクションに対応す
る
- 広場: 通り抜けるといったアクションに対応
また、各ノードは、中心のグリッドに加えて、大きさを持つ。その大きさは、同じアク
ションが実行できる範囲として定義する。

探索は、道に沿って移動しながら実施する。行き止まりに到達した場合、 最も近い未探索
のグリッドの探索を行う。探索は、以下のステップを実行する。
1. VLM による道の判定。VLM により、 そのグリッドで実行できるアクションの判定を行う。
2. グリッドの観測状態の更新。現在のグリッドに対する観測状態をマークする。また、
道の進行方向以外のグリッドも、同じ観測となるため、観測済みとマークする。
3. ノードの抽出: 観測される アクション の結果に応じて、ノードの抽出を行う。
分かれ道は、通り過ぎると 1 本道へと変化する。こうした 取りうるアクション の変化が
生じる点をノードとして抽出する。抽出されたノードは、一つ前のノードとエッジで
選択させる。

分かれ道のあるノードは、再訪ノードリストへと登録する。
また、各エッジは観察回数を記録しておき、異なる方向から 2 回観察できるようにす
る。
なお、向きによって、新たなノードが検出される場合がある。その場合、
距離が一定値以上の場合、新たなノードとして登録し、エッジの追加を行う。

4. 画像の記録: その座標、方向の画像を ルートメモリ として記録する
5. 次のアクション決定: 移動に問題ない限り、道に沿って進む移動を続ける。この場合、
1m 移動後、Step1 を実施する。

ロボットが行き止まりや範囲外に到達した場合、探索する必要のある場所へと移動後、
Step1 へ移動する。その場合、 
1)再訪ノードリストにあるノード、2) 観察回数が 2 回未満のエッジ、3) 未観測のグリッド
の候補順での探索を行う


ーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーーー

道案内を行うためには、ルートパースペクティブの獲得が必要である。
その準備として、トポロジカルマップの構築およびルートメモリの獲得を行う。

トポロジカルマップの構築では、環境内に配置されたグリッドマップ（現状では1m四方）を対象として、ロボットが移動しながら探索を行い、ノードの中心となるグリッドを検出する。
探索範囲は事前に定義し、その範囲内でグリッドの探索を実施する。各グリッドについては、探索中の状態（未観測、観測完了など）を記録しながら探索を進める。

各ノードは、ルートパースペクティブ内におけるアクションと対応付けられる地点であり、VLMを用いて判定を行う。対象とするアクションは以下の通りである。
・分かれ道：曲がる、進行方向を選択するといったアクションに対応
・行き止まり、エスカレータ、扉など：探索範囲外であること、または障害物センサ等により移動不能と判定される地点であり、止まる、上に上がる、外に出るといったアクションに対応
・広場：通り抜けるといったアクションに対応
また、各ノードは中心となるグリッドに加えて大きさを持つ。この大きさは、同一のアクションが実行可能な範囲として定義される。



探索は、基本的に道に沿って移動しながら実施する。行き止まりに到達した場合には、最も近い未探索のグリッドへ移動し、探索を再開する。探索は以下の5ステップで構成される。

Step1. VLMによる道の判定
現在のグリッドにおいて実行可能なアクションを、VLMにより判定する。

Step2. グリッドの観測状態の更新
現在のグリッドを観測済みとしてマークする。また、道の進行方向以外の隣接グリッドについても、同様に観測済みとして扱う。

Step3. ノードの抽出
観測されたアクションの結果に応じてノードを抽出する。分かれ道は通過後に1本の道へと変化するため、このような取りうるアクションの変化が生じる地点をノードとして抽出する。
抽出されたノードは、直前のノードとエッジによって接続される。分かれ道を含むノードは、再訪ノードリストに登録する。
また、各エッジには観察回数を記録し、異なる方向から2回以上観察されることを目標とする。なお、ロボットの向きによって新たなノードが検出される場合がある。
この場合、既存ノードとの距離が一定値以上であれば、新たなノードとして登録し、対応するエッジを追加する。

Step4. 画像の記録
各ノードにおいて、その座標および向きに対応する画像をルートメモリとして記録する。

Step5. 次のアクションの決定
移動に問題がない限り、道に沿った移動を継続する。この際、1m移動するごとにStep1へ戻る。
ロボットが行き止まり、または探索範囲外に到達した場合には、次に探索すべき地点へ移動した後、Step1に戻る。探索対象の優先順位は以下の通りである。
 1. 再訪ノードリストに登録されたノード
 2. 観察回数が2回未満のエッジ
 3. 未観測のグリッド

"""