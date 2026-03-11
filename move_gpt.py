#!/usr/bin/env python3
"""
DFS Topological Mapping using GPT Vision API (ROS)

This script extends your original code to:
 - Use GPT Vision API to detect branches at each view
 - Build a topological graph (nodes + directed edges with directions)
 - Explore all branches using Depth-First Search (DFS)
 - Re-use your existing movement primitives and ROS topics

Notes / assumptions:
 - The OpenAI/GPT call functions are implemented using the pattern you used earlier
   (openai.chat.completions.create with model="gpt-4o"). Adjust to your real client
   if needed (for example OpenAI Python client v1 vs older interfaces).
 - The GPT Vision prompt asks for a strict JSON response listing branches like:
     {"branches": ["straight","left","right"]}
 - This script is written to be run in a ROS environment with the following topics available:
     /pose_6d (PoseWithCovarianceStamped), camera image topic (set below), /map (OccupancyGrid)
 - Movement is time-based (10s per move) using your existing `move` function. In a highly
   dynamic/precise robot you'd replace that by action clients, move_base goals, or odometry-based motion.
 - This code is a direct integration and keeps the same style as your original program but
   adds DFS management and map storage.

Before running:
 - Set your image_topic variable to whichever camera you use.
 - Make sure `openai` is properly configured and authenticated in your environment.

"""

import rospy
import tf
import time
import copy
import json
import base64
import select
import uuid

import numpy as np
import cv2

from cv_bridge import CvBridge
from sensor_msgs.msg import Image, CompressedImage
from nav_msgs.msg import OccupancyGrid
from geometry_msgs.msg import Twist
from geometry_msgs.msg import PoseWithCovarianceStamped

# ========== Configuration ==========
IMAGE_TOPIC = ("usb_cam/image_raw", Image)  # change if needed
MAP_TOPIC = "/map"
POSE_TOPIC = "/pose_6d"

# Movement durations and velocities (tune for your robot)
MOVE_DURATION_SEC = 10.0
TURN_DURATION_SEC = 4.0

# Similarity threshold for using GPT-provided location hints (not used here but kept)
SIMILARITY_THRESHOLD = 0.85

# Camera view angle (rad) - kept from your code
view_angle = 2

# ====================================

# Global state populated by callbacks
x = y = z = None
image_np = None
grid = None
width = height = resolution = x0 = y0 = None

bridge = CvBridge()

# Topological map structures
# nodes: id -> {"repr_image": base64, "pose":(x,y,yaw)}
nodes = {}
# graph: node_id -> list of (neighbor_node_id, direction_str)
graph = {}
# visited edges: (from_id, direction) -> True when explored
edge_visited = {}

# Stack for DFS: list of (node_id, iterator over unexplored directions)
# We'll manage exploration using explicit stack so we can resume after moving

# Movement commands
cmd_vel_pub = None
stop = Twist()
stop.linear.x = 0.0
stop.angular.z = 0.0

front = Twist(); front.linear.x = 0.1; front.angular.z = 0.0
front_l = Twist(); front_l.linear.x = 0.1; front_l.angular.z = 0.05
front_r = Twist(); front_r.linear.x = 0.1; front_r.angular.z = -0.05
turn_l = Twist(); turn_l.linear.x = 0.0; turn_l.angular.z = 0.1
turn_r = Twist(); turn_r.linear.x = 0.0; turn_r.angular.z = -0.1

# Utility: encode cv2 image (numpy) into base64 jpeg string
def encode_image_b64(cv_image):
    _, buffer = cv2.imencode('.jpg', cv_image)
    return base64.b64encode(buffer).decode('utf-8')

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

# ------------------ OpenAI / GPT calls ------------------
# NOTE: this uses the same style you used earlier (openai.chat.completions.create)
# You might need to adapt to your OpenAI client library.

import openai


def call_openai_image_branches(image_b64):
    """
    Ask GPT to detect branches from the image. Returns a list of directions among:
    'straight', 'left', 'right', 'dead_end'.

    Expected GPT JSON response (single JSON object):
    {"branches": ["straight","left","right"]}
    """

    prompt = (
        "あなたはロボットの前方カメラ画像を解析するAIです。
"
        "画像を見て、この地点から見える通路の分岐（branch）をすべて列挙してください。
"
        "出力は厳密なJSON形式のみで、次のフォーマットに従ってください。
"
        "{" + '"branches": ["straight","left","right"]' + "}
"
        "可能な方向の語は 'straight' (正面に続く通路), 'left' (左方向に通路), 'right' (右方向に通路), 'dead_end' (行き止まり) のいずれかです。
"
        "画像は後で与えられます。画像の中の通路入口（幅があり進入可能な領域）を 'branches' に含めてください。
"
    )

    try:
        # Compose messages in the same structure as your earlier code
        res = openai.ChatCompletion.create(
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
        # Try to extract JSON object from the response
        # Allow response that may include surrounding text, so find first '{' and last '}'
        start = text.find('{')
        end = text.rfind('}')
        if start == -1 or end == -1:
            rospy.logwarn("GPT did not return JSON object for branches. Returning empty list.")
            return []
        json_text = text[start:end+1]
        parsed = json.loads(json_text)
        if 'branches' in parsed and isinstance(parsed['branches'], list):
            # sanitize directions
            dirs = []
            for d in parsed['branches']:
                ds = d.lower().strip()
                if ds in ('straight','left','right','dead_end'):
                    dirs.append(ds)
            return dirs
        else:
            return []

    except Exception as e:
        rospy.logerr(f"call_openai_image_branches error: {e}")
        return []

# ------------------ High-level mapping utilities ------------------

def create_node_from_view(cv_image, pose=None):
    node_id = str(uuid.uuid4())
    nodes[node_id] = {
        'repr_image_b64': encode_image_b64(cv_image),
        'pose': pose
    }
    graph[node_id] = []
    return node_id


def add_edge(from_id, to_id, direction):
    # add directed edge with direction label
    if from_id not in graph:
        graph[from_id] = []
    # avoid duplicate edges with same direction
    for (n,d) in graph[from_id]:
        if n == to_id and d == direction:
            return
    graph[from_id].append((to_id, direction))

# ------------------ Movement helper (your original move with small refactor) ------------------

def input_wait(comment):
    print(comment + " -- enterで1秒後に開始", end="", flush=True)
    while not rospy.is_shutdown():
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            _ = sys.stdin.readline()
            rospy.loginfo("キー入力検出、開始")
            break
    rospy.sleep(1.0)


def move(to, duration=MOVE_DURATION_SEC):
    """Publish velocity `to` for `duration` seconds. Allow interrupt by Enter."""
    input_wait("移動実行")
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
        # wait for resume
        rospy.sleep(1.0)
        rospy.loginfo("move: waiting for resume (press enter)")
        while not rospy.is_shutdown():
            rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
            if rlist:
                _ = sys.stdin.readline()
                rospy.loginfo("move: resumed")
                break
            rospy.sleep(0.05)
        # resume remaining time
        remaining = duration - (stop_time - start_time).to_sec()
        if remaining > 0:
            cmd_vel_pub.publish(to)
            rospy.sleep(remaining)

    cmd_vel_pub.publish(stop)

# Convenience wrappers

def move_forward():
    move(front, duration=MOVE_DURATION_SEC)

def move_forward_left():
    move(front_l, duration=MOVE_DURATION_SEC)

def move_forward_right():
    move(front_r, duration=MOVE_DURATION_SEC)

def rotate_left():
    move(turn_l, duration=TURN_DURATION_SEC)

def rotate_right():
    move(turn_r, duration=TURN_DURATION_SEC)

# ------------------ Direction -> movement mapping ------------------

def execute_direction(direction):
    """Convert a direction label into movement primitive and execute it."""
    rospy.loginfo(f"Executing direction: {direction}")
    if direction == 'straight':
        move_forward()
    elif direction == 'left':
        # try gentle left-forward first
        move_forward_left()
    elif direction == 'right':
        move_forward_right()
    elif direction == 'dead_end':
        # nothing to move, we should rotate to backtrack
        rospy.loginfo("Dead end - will not move forward")
    else:
        rospy.logwarn(f"Unknown direction: {direction}")

# ------------------ DFS exploration logic ------------------

def dfs_explore(start_node_id):
    """
    Perform DFS over all branches. The algorithm:
      - At each node, query GPT for visible branches (directions)
      - For each direction not yet explored from this node, execute movement to traverse it,
        capture new view -> create/find node -> add edge -> recursively explore
      - After exploring a branch, backtrack to the previous node (by rotating 180 degrees and moving back)

    Note: Since we do not have precise odometry-based place recognition inside GPT, we treat a
    newly seen frame as a new node. In practice you can augment this by sending recent node images
    to GPT for place matching.
    すべての分岐に対してDFSを実行します。アルゴリズムは以下のとおりです。
- 各ノードで、GPTに可視分岐（方向）を照会します。
- このノードからまだ探索されていない各方向について、移動を実行してその方向を横断します。

新しいビューをキャプチャ -> ノードを作成/検索 -> エッジを追加 -> 再帰的に探索
- 分岐を探索した後、前のノードに戻ります（180度回転して戻る）。

注：GPTには正確なオドメトリベースの場所認識機能がないため、
新たに見たフレームを新しいノードとして扱います。実際には、場所のマッチングのために、最近のノード画像をGPTに送信することで、これを拡張できます。
    """

    stack = [(start_node_id, None, iter([]))]  # each item: (node_id, parent_id, iter_of_dirs)

    while stack and not rospy.is_shutdown():
        node_id, parent_id, dirs_iter = stack[-1]

        # If iterator is empty, we need to obtain branches for this node
        if dirs_iter is None or getattr(dirs_iter, '__len__', None) == 0:
            # decode representative image and ask GPT for branches
            repr_b64 = nodes[node_id]['repr_image_b64']
            rospy.loginfo(f"Querying GPT for branches at node {node_id}")
            branches = call_openai_image_branches(repr_b64)
            # store branch signature for this node (used later for junction matching)
            nodes.setdefault(node_id, {})
            nodes[node_id]['branch_signature'] = sorted(branches)
            # Remove duplicates and dead_end logic
            branches = list(dict.fromkeys(branches))
            # Filter out trivial dead_end if straight available
            if 'dead_end' in branches and len(branches) > 1:
                branches = [b for b in branches if b != 'dead_end']

            # store unexplored directions for the node
            # we will use list so we can pop directions as we explore
            unexplored = []
            for b in branches:
                key = (node_id, b)
                if key not in edge_visited:
                    unexplored.append(b)
            # replace top of stack with iterable
            stack[-1] = (node_id, parent_id, iter(unexplored))
            dirs_iter = stack[-1][2]

        try:
            direction = next(dirs_iter)
        except StopIteration:
            # all directions explored at this node -> pop and backtrack
            rospy.loginfo(f"All directions explored for node {node_id}. Backtracking.")
            stack.pop()
            if parent_id is not None:
                # To backtrack physically: rotate 180 deg and move forward (approx)
                rospy.loginfo("Backtracking: rotate 180 and move")
                rotate_left(); rotate_left()
                move_forward()
                # rotate to original orientation
                rotate_left(); rotate_left()
            continue

        # If this direction is already marked explored from this node, skip
        if edge_visited.get((node_id, direction), False):
            rospy.loginfo(f"Direction {direction} from {node_id} already visited. Skipping.")
            continue

        # Mark as visited immediately (prevents re-entrance in multi-path cases)
        edge_visited[(node_id, direction)] = True

        # Execute movement corresponding to this direction
        execute_direction(direction)

        # After movement, capture new view
        rospy.wait_for_message(*(IMAGE_TOPIC[:2]))
        if image_np is None:
            rospy.logwarn("No image after moving - skipping branch")
            continue
        new_image = copy.deepcopy(image_np)

        # --- GPT による Same-node（場所同一性）判定（キャッシュ付き） ---
        # GPT 判定キャッシュ
        if 'gpt_same_cache' not in globals():
            global gpt_same_cache
            gpt_same_cache = {}

        def cache_key(b64_a, b64_b):
            # 並び順を固定化してキャッシュキーにする（左右入れ替わり対策）
            return tuple(sorted([b64_a[:200], b64_b[:200]]))  # 全部は重いので先頭だけ

        def gpt_same_location_cached(b64_a, b64_b):
            k = cache_key(b64_a, b64_b)
            if k in gpt_same_cache:
                return gpt_same_cache[k]
            same, conf = gpt_same_location(b64_a, b64_b)
            gpt_same_cache[k] = (same, conf)
            return same, conf
        import base64, json

        def encode_img_np_to_b64(img_np):
            import cv2
            _, buf = cv2.imencode('.jpg', img_np)
            return base64.b64encode(buf).decode('utf-8')

        def gpt_same_location(b64_a, b64_b):
            prompt = """
            あなたは視覚シーンの同一性を判定するAIです。
            以下の2つの画像が同じ場所から撮影された可能性が高いかを判定してください。
            JSON のみで回答してください：
            {"same_location": true/false, "confidence": 数値, "reason": "説明"}
            """
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": [
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_a}"}},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_b}"}}
                    ]}
                ]
            )
            data = json.loads(resp.choices[0].message["content"])
            return data.get("same_location", False), data.get("confidence", 0.0)

        # --- 現在の画像を b64 化 ---
        new_b64 = encode_img_np_to_b64(new_image)

        same_node_id = None
        for nid, info in nodes.items():
            ref_b64 = info['repr_image_b64']
            same, conf = gpt_same_location_cached(new_b64, ref_b64)
            rospy.loginfo(f"GPT場所判定: node={nid} same={same} conf={conf}")
            if same and conf > 0.75:  # 信頼度しきい値
                same_node_id = nid
                break

        # ==== [追加ロジック開始：三次ノードの同一性判定（junction重複防止） + junctionレベルGPTキャッシュ] ====
        # junctionレベルGPT判定キャッシュ
        if 'gpt_junction_cache' not in globals():
            global gpt_junction_cache
            gpt_junction_cache = {}

        def junc_cache_key(b64_a, b64_b):
            return tuple(sorted([b64_a[:200], b64_b[:200]]))

        def gpt_same_junction_cached(b64_a, b64_b):
            k = junc_cache_key(b64_a, b64_b)
            if k in gpt_junction_cache:
                return gpt_junction_cache[k]
            same, conf = gpt_same_location_cached(b64_a, b64_b)
            gpt_junction_cache[k] = (same, conf)
            return same, conf
        # Decide whether this traversal leads to an existing junction node or a new node.
        # If the originating node had multiple branches (branch_signature length >=2), treat
        # this as part of a junction. We will try to find an existing junction node that
        # GPT-determines to be the same; if found, reuse it as the junction node. Otherwise
        # create a new node and mark it as a junction.
        origin_branches = nodes.get(node_id, {}).get('branch_signature', [])
        new_node_id = None
        # If origin is a junction candidate (multiple visible branches), try to match existing junctions
        if len(origin_branches) >= 2:
            rospy.loginfo(f"Origin node {node_id} has branch_signature={origin_branches}; trying to match existing junctions")
            # collect existing nodes already marked as junctions
            junction_candidates = [nid for nid, info in nodes.items() if info.get('is_junction')]
            matched = False
            for jn in junction_candidates:
                ref_b64 = nodes[jn]['repr_image_b64']
                same, conf = gpt_same_location_cached(new_b64, ref_b64)
                rospy.loginfo(f"Comparing to junction {jn}: same={same} conf={conf}")
                if same and conf > 0.75:
                    rospy.loginfo(f"Reusing existing junction node {jn} for this branch")
                    new_node_id = jn
                    matched = True
                    break
            # If none matched, we'll create a new junction node below
            if not matched:
                rospy.loginfo("No existing junction matched; will create a new junction node")
        # If we didn't yet decide a node (either origin was not a junction candidate, or no match),
        # fall back to normal same-node logic (matching against any node)
        if new_node_id is None:
            if same_node_id:
                new_node_id = same_node_id
            else:
                new_node_id = create_node_from_view(new_image, pose=(x,y,z))
                # If origin was junction candidate, mark this newly created node as a junction
                if len(origin_branches) >= 2:
                    nodes[new_node_id]['is_junction'] = True
        else:
            # We reused an existing junction; optionally update its representative image (keep first)
            pass
# ==== [追加ロジックここまで] ====

        # Add edge (node_id -> new_node_id) labeled by direction
        add_edge(node_id, new_node_id, direction)

        # Also add reverse edge for backtracking (optional)
        add_edge(new_node_id, node_id, 'back')

        rospy.loginfo(f"Discovered node {new_node_id} from {node_id} via {direction}")

        # Push the new node to stack to explore its branches
        stack.append((new_node_id, node_id, iter([])))

    rospy.loginfo("DFS exploration complete")

# ------------------ Main execution ------------------

def main():
    global cmd_vel_pub

    rospy.init_node('dfs_topo_mapping')

    rospy.Subscriber(POSE_TOPIC, PoseWithCovarianceStamped, callback_pose)
    # image subscription choice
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

    # Create start node from current image
    start_image = copy.deepcopy(image_np)
    start_node = create_node_from_view(start_image, pose=(x,y,z))

    rospy.loginfo(f"Start node: {start_node}")

    # Run DFS exploration
    dfs_explore(start_node)

    # After exploration, save graph and nodes to JSON
    out = {
        'nodes': {nid: {'pose': nodes[nid]['pose'], 'repr_image_b64': nodes[nid]['repr_image_b64']} for nid in nodes},
        'graph': {nid: [{'to': t, 'dir': d} for (t,d) in graph[nid]] for nid in graph}
    }

    with open('/tmp/topo_map.json', 'w') as f:
        json.dump(out, f)

    rospy.loginfo('Saved topo_map to /tmp/topo_map.json')


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass


##############################################################################################################################################################################################################################################################################################################################################
##############################################################################################################################################################################################################################################################################################################################################
##############################################################################################################################################################################################################################################################################################################################################
##############################################################################################################################################################################################################################################################################################################################################
##############################################################################################################################################################################################################################################################################################################################################
##############################################################################################################################################################################################################################################################################################################################################
##############################################################################################################################################################################################################################################################################################################################################
##############################################################################################################################################################################################################################################################################################################################################
##############################################################################################################################################################################################################################################################################################################################################
##############################################################################################################################################################################################################################################################################################################################################




#!/usr/bin/env python3
"""
DFS Topological Mapping using GPT Vision API (ROS)

This script extends your original code to:
 - Use GPT Vision API to detect branches at each view
 - Build a topological graph (nodes + directed edges with directions)
 - Explore all branches using Depth-First Search (DFS)
 - Re-use your existing movement primitives and ROS topics

Notes / assumptions:
 - The OpenAI/GPT call functions are implemented using the pattern you used earlier
   (openai.chat.completions.create with model="gpt-4o"). Adjust to your real client
   if needed (for example OpenAI Python client v1 vs older interfaces).
 - The GPT Vision prompt asks for a strict JSON response listing branches like:
     {"branches": ["straight","left","right"]}
 - This script is written to be run in a ROS environment with the following topics available:
     /pose_6d (PoseWithCovarianceStamped), camera image topic (set below), /map (OccupancyGrid)
 - Movement is time-based (10s per move) using your existing `move` function. In a highly
   dynamic/precise robot you'd replace that by action clients, move_base goals, or odometry-based motion.
 - This code is a direct integration and keeps the same style as your original program but
   adds DFS management and map storage.

Before running:
 - Set your image_topic variable to whichever camera you use.
 - Make sure `openai` is properly configured and authenticated in your environment.
 GPT Vision API (ROS) を使用した DFS トポロジカルマッピング

このスクリプトは、元のコードを以下の機能に拡張します。
- GPT Vision API を使用して、各ビューにおける分岐を検出します。
- トポロジカルグラフ (ノード + 方向付き有向エッジ) を構築します。
- 深さ優先探索 (DFS) を使用してすべての分岐を探索します。
- 既存の移動プリミティブと ROS トピックを再利用します。

注意事項 / 前提条件:
- OpenAI/GPT 呼び出し関数は、以前に使用したパターン (openai.chat.completions.create で model="gpt-4o" を指定) を使用して実装されています。必要に応じて、実際のクライアントに合わせて調整してください。
(例: OpenAI Python クライアント v1 と古いインターフェース)。
- GPT Visionのプロンプトは、次のようなブランチを列挙した厳密なJSONレスポンスを要求します。
{"branches": ["straight","left","right"]}
- このスクリプトは、以下のトピックが利用可能なROS環境で実行するように記述されています。
/pose_6d (PoseWithCovarianceStamped)、カメラ画像トピック(下記で設定)、/map (OccupancyGrid)
- 移動は既存の`move`関数を使用して時間ベース(1移動あたり10秒)で行われます。高度に動的/高精度なロボットでは、これをアクションクライアント、move_baseゴール、またはオドメトリベースのモーションに置き換えます。
- このコードは直接統合されており、元のプログラムと同じスタイルを維持していますが、
DFS管理とマップストレージが追加されています。

実行前に:
- 使用するカメラに応じてimage_topic変数を設定します。
- `openai`が環境で適切に構成され、認証されていることを確認してください。

"""

import rospy
import tf
import time
import copy
import json
import base64
import select
import uuid

import numpy as np
import cv2

import math 
import sys


from cv_bridge import CvBridge
from sensor_msgs.msg import Image, CompressedImage
from nav_msgs.msg import OccupancyGrid
from geometry_msgs.msg import Twist
from geometry_msgs.msg import PoseWithCovarianceStamped




# ========== Configuration ==========
IMAGE_TOPIC = ("usb_cam/image_raw", Image)  # change if needed
MAP_TOPIC = "/map"
POSE_TOPIC = "/pose_6d"

# Movement durations and velocities (tune for your robot)
MOVE_DURATION_SEC = 10.0
TURN_DURATION_SEC = 4.0

# Similarity threshold for using GPT-provided location hints (not used here but kept)
SIMILARITY_THRESHOLD = 0.85

# Camera view angle (rad) - kept from your code
view_angle = 2

# ====================================

# Global state populated by callbacks
x = y = z = None
image_np = None
grid = None
width = height = resolution = x0 = y0 = None

bridge = CvBridge()

# Topological map structures
# nodes: id -> {repr_image_b64, pose, branch_signature, is_junction}
nodes = {}
# graph: node_id -> list of (neighbor_node_id, direction_str)
graph = {}
# visited edges: (from_id, direction) -> True when explored
edge_visited = {}

# Movement commands
cmd_vel_pub = None
stop = Twist()
stop.linear.x = 0.0
stop.angular.z = 0.0

front = Twist(); front.linear.x = 0.1; front.angular.z = 0.0
front_l = Twist(); front_l.linear.x = 0.1; front_l.angular.z = 0.05
front_r = Twist(); front_r.linear.x = 0.1; front_r.angular.z = -0.05
turn_l = Twist(); turn_l.linear.x = 0.0; turn_l.angular.z = 0.1
turn_r = Twist(); turn_r.linear.x = 0.0; turn_r.angular.z = -0.1

# ===============================
# OpenAI / GPT integration
# ===============================
import openai

openai.api_key = ""

# Utility: encode cv2 image (numpy) into base64 jpeg string
def encode_image_b64(cv_image):
    _, buffer = cv2.imencode('.jpg', cv_image)
    return base64.b64encode(buffer).decode('utf-8')

# 1) Branch detection (already in your code)
def call_openai_image_branches(image_b64):
    print("call_openai_image_branches")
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
            rospy.logwarn("GPT did not return JSON object for branches. Returning empty list.")
            return []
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
            print(dirs)
            return dirs
        else:
            print("output_null")
            return []
    except Exception as e:
        rospy.logerr(f"call_openai_image_branches error: {e}")
        return []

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
    print("select_mvoe")
    prompt=st+"通路は画像のどの方向へ続いていますか。正面、やや左、やや右、真左、真右のどれですか。"
    res=call_openai_image(image,prompt)[0]
    #print(res)

    prompt="以下の二重鍵括弧内の文に「正面」、「やや左」、「やや右」、「真左」、「真右」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「正面」の場合は1、「やや左」の場合は2、「やや右」の場合は3、「真左」の場合は4、「真右」の場合は5を出力してください。「「"+res+"」」"
    res=call_openai_str(prompt)
    try:
        output=int(res[0])
        print(output)
        return output
    except ValueError:
        return call_openai_image_move(image,st)
    



# 2) Same-location judgement (new function requested in mode B)
# Returns (same: bool, confidence: float)
def call_openai_same_location(b64_a, b64_b, mode="default"):
    print("call_openai_same_location,"+mode)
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

    try:
        res = openai.chat.completions.create(
            model="gpt-4o-mini",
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
            print("output err")
            return False, 0.0
        parsed = json.loads(text[start:end+1])
        same = parsed.get('same_location', False)
        conf = parsed.get('confidence', 0.0)
        # normalize confidence to float
        try:
            conf = float(conf)
        except Exception:
            conf = 0.0
        print(bool(same), conf)
        return bool(same), conf
    except Exception as e:
        rospy.logerr(f"call_openai_same_location error: {e}")
        return False, 0.0

# Local caches for GPT same-location judgments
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

# ===============================
# High-level mapping utilities
# ===============================

def create_node_from_view(cv_image, pose=None, is_junction=False, branches=None):
    print("create_node_from_view")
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
    print(comment + " -- enterで1秒後に開始", end="", flush=True)
    while not rospy.is_shutdown():
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            _ = sys.stdin.readline()
            rospy.loginfo("キー入力検出、開始")
            break
    rospy.sleep(1.0)


def move(to, duration=MOVE_DURATION_SEC):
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

    print("stop move")
    cmd_vel_pub.publish(stop)

# Convenience wrappers

def move_forward():
    move(front, duration=MOVE_DURATION_SEC)

def move_forward_left():
    move(front_l, duration=MOVE_DURATION_SEC)

def move_forward_right():
    move(front_r, duration=MOVE_DURATION_SEC)

def rotate_left():
    move(turn_l, duration=TURN_DURATION_SEC)

def rotate_right():
    move(turn_r, duration=TURN_DURATION_SEC)

def rotate(deg):
    if deg >=0:
        move(turn_l, duration=deg*10)
    else:
        move(turn_r, duration=-deg*10)


# ------------------ Direction -> movement mapping ------------------

def execute_direction(direction,branches,image):
    branche_num=[]
    for i in branches:
        if i =='straight':
            branche_num.append(0)
        elif i =='left':
            branche_num.append(-1)
        elif i =='right':
            branche_num.append(1)
        else:
            print("not straight or left or right")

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
    elif move_num==1:
        move_forward()
    elif move_num==2:
        move_forward_left()
    elif move_num==3:
        move_forward_right()
    elif move_num==4:
        rotate_left()
    elif move_num==5:
        rotate_right()
    else:
        rospy.loginfo("deadend")
    

        


# ------------------ DFS exploration logic ------------------

def dfs_explore(start_node_id):
    stack = [(start_node_id, None, iter([]))]

    # Precompute junction candidates list helper
    def junction_candidates():
        return [nid for nid, info in nodes.items() if info.get('is_junction')]

    while stack and not rospy.is_shutdown():
        print("start while")
        node_id, parent_id, dirs_iter = stack[-1]

        if dirs_iter is None or getattr(dirs_iter, '__len__', None) == 0:
            repr_b64 = nodes[node_id]['repr_image_b64']
            rospy.loginfo(f"Querying GPT for branches at node {node_id}")
            branches = call_openai_image_branches(repr_b64)
            nodes.setdefault(node_id, {})
            nodes[node_id]['branch_signature'] = sorted(branches)
            branches = list(dict.fromkeys(branches))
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
# ループのたびに必ず最新のノード画像
            repr_b64 = nodes[node_id]['repr_image_b64']

            # ループのたびに必ず最新のブランチ情報
            if 'branch_signature' not in nodes[node_id]:
                branches = call_openai_image_branches(repr_b64)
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

        try:
            direction = next(dirs_iter)

        except StopIteration:
            # ★ すべての方向を探索し終えたので、親に戻る
            rospy.loginfo(f"All directions explored for node {node_id}. Backtracking.")

            stack.pop()

            if parent_id is not None:

                parent_node = nodes[parent_id]["pose"]
                current_node = nodes[node_id]["pose"]

                # 現在位置
                cx, cy = current_node[0], current_node[1]
                cyaw = current_node[2]

                # 親ノード位置
                px, py = parent_node[0], parent_node[1]

                # 目標方向（現在 → 親ノード）
                target_angle = math.atan2(py - cy, px - cx)

                # 回転角を計算して回転
                diff_angle = math.atan2(math.sin(target_angle - cyaw),
                                        math.cos(target_angle - cyaw))

                rospy.loginfo(f"Backtracking: rotating {diff_angle} rad toward parent node")

                rotate(diff_angle)

                # 距離を計算して前進
                dist = math.sqrt((px - cx)**2 + (py - cy)**2)
                rospy.loginfo(f"Backtracking: moving forward {dist} m")

                move_forward(dist)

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
        execute_direction(direction,branches,repr_b64)
        rospy.wait_for_message(*(IMAGE_TOPIC[:2]))
        if image_np is None:
            rospy.logwarn("No image after moving - skipping branch")
            continue
        new_image = copy.deepcopy(image_np)
        new_b64 = encode_image_b64(new_image)

        # 1) Try to match any existing node (general same-location)
        same_node_id = None
        for nid, info in nodes.items():
            ref_b64 = info['repr_image_b64']
            same, conf = gpt_same_location_cached(new_b64, ref_b64)
            rospy.loginfo(f"GPT場所判定: node={nid} same={same} conf={conf}")
            if same and conf > 0.75:
                same_node_id = nid
                break

        # 2) Junction-level matching if origin looks like a junction
        origin_branches = nodes.get(node_id, {}).get('branch_signature', [])
        new_node_id = None
        if len(origin_branches) >= 2:
            rospy.loginfo(f"Origin node {node_id} has branch_signature={origin_branches}; trying to match existing junctions")
            for jn in junction_candidates():
                ref_b64 = nodes[jn]['repr_image_b64']
                same, conf = gpt_junction_same_location_cached(new_b64, ref_b64)
                rospy.loginfo(f"Comparing to junction {jn}: same={same} conf={conf}")
                if same and conf > 0.70:
                    rospy.loginfo(f"Reusing existing junction node {jn} for this branch")
                    new_node_id = jn
                    break
            if new_node_id is None:
                rospy.loginfo("No existing junction matched; will create a new junction node")

        # 3) Decide final node
        if new_node_id is None:
            if same_node_id is not None:
                new_node_id = same_node_id
            else:
                # create node (mark as junction if its branches >=2)
                new_branches = call_openai_image_branches(new_b64)
                is_junc = len(new_branches) >= 2
                new_node_id = create_node_from_view(new_image, pose=(x,y,z), is_junction=is_junc, branches=new_branches)
        else:
            # reused junction node
            pass

        add_edge(node_id, new_node_id, direction)
        add_edge(new_node_id, node_id, 'back')

        rospy.loginfo(f"Discovered node {new_node_id} from {node_id} via {direction}")

        stack.append((new_node_id, node_id, iter([])))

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
#    np_arr = np.fromstring(msg.data, np.uint8)
    np_arr = np.frombuffer(msg.data, dtype=np.uint8)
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
    start_is_junc = len(start_branches) >= 2
    start_node = create_node_from_view(start_image, pose=(x,y,z), is_junction=start_is_junc, branches=start_branches)

    rospy.loginfo(f"Start node: {start_node}")

    dfs_explore(start_node)

    print("fin dfs")

    out = {
        'nodes': {nid: {'pose': nodes[nid]['pose'], 'repr_image_b64': nodes[nid]['repr_image_b64'], 'is_junction': nodes[nid].get('is_junction', False), 'branch_signature': nodes[nid].get('branch_signature', [])} for nid in nodes},
        'graph': {nid: [{'to': t, 'dir': d} for (t,d) in graph[nid]] for nid in graph}
    }

    with open('/tmp/topo_map.json', 'w') as f:
        json.dump(out, f)

    rospy.loginfo('Saved topo_map to /tmp/topo_map.json')


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
