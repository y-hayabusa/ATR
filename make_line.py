#!/usr/bin/env python

from openai import OpenAI
import json
import cv2
import numpy as np
import os
import base64
import openai
import rospy
import time

client = OpenAI(api_key="REMOVED_API_KEY")


bagname="2025-05-29-2"
imagenum="27"#分かれ道

bagname="2025-05-27"
imagenum="150"#分かれ道

bagname="2025-05-29-2"
#imagenum="18"#分かれ道

imagenum="34"#分かれ道

bagname="2025-05-27"

imagenum="7298"#分かれ道
imagenum="6439"#分かれ道
imagenum="6479"#分かれ道
imagenum="6635"#分かれ道
imagenum="6583"#分かれ道
#imagenum="4827"#分かれ道
#imagenum="7242"#分かれ道
#magenum="7300"#分かれ道
#imagenum="6960"#8ok
#imagenum="6764"#8ok
#imagenum="7133"#8ok
#imagenum="7280"
#imagenum="7303"
#imagenum="7322"
imagenum="6349"
imagenum="6503"
imagenum="5842"
imagenum="7280"
imagenum="7300"#分かれ道
imagenum="7679"#分かれ道
#imagenum="7709"#分かれ道
imagenum="7789"#分かれ道 この下は最後のプロンプトでそこそこよさそう　　この画像はぶつかる
imagenum="6387"


#した二つのプロンプトから数字で抽出したい

#imagenum="7800"#分かれ道
#imagenum="7815"#分かれ道

#imagenum="6349"
#imagenum="6393"

#imagenum="4133"
#imagenum="6632"


#bagname="2025-05-29-2"
#imagenum="26"#分かれ道imaiti

print((bagname,imagenum))

filename=os.path.normpath(os.path.join(os.getcwd(),"../image/bag_image_"+bagname+"_"+imagenum+".jpg"))
#filename=os.path.normpath(os.path.join(os.getcwd(),"../image/2025-06-04-1_1.jpg"))
# 入力画像のパス
image_path = filename

with open(image_path, "rb") as f:
    image_b64 = base64.b64encode(f.read()).decode("utf-8")

def call_openai_api_inter(image,count):#[{'xy': [0.25, 0.5], 'direction': 'left'}, {'xy': [0.75, 0.5], 'direction': 'right'}]
    print(count)
    if count==10:
        return None
    else:
        try:
            # GPT APIを呼び出し


    #        prompt = """
    #        この画像に写っているものをJSON形式で出力してください。
    #        さらに、画像内に分かれ道はありますか。ある場合は1をない場合は0を出力してください。
    #        形式は以下の例に従ってください。

    #        例:
    #        "内容":[
    #        {"物体": "廊下上のスペース", "特徴": "商業施設やショッピングモールの一部と思われる通路。床は明るめの色で、奥に店舗が続いています"},
    #        {"物体": "黒い壁と表示", "特徴": "右奥の壁は黒く、そこに白い縦書きの文字が表示されています。店舗の案内や看板の一部のようです"}
    #        ],
    #        "分かれ道":"0"
    #        """

            prompt = """

あなたは移動ロボットの視覚ナビゲーション解析AIです。
提供された画像を注意深く解析し、安全に移動可能な通路または通路を特定してください。

安全かつ移動可能な通路（壁や障害物に近すぎないもの）ごとに、以下の値を推定してください。

通路の入口における安全な中心線のおおよその正規化座標（u, v）

この点は、ロボットが安全に前進できる、障害物のない開けた領域の中央を表す必要があります。

目に見える障害物の近くの端や領域は避けてください。

左上隅は（0,0）、右下隅は（1,1）です。

画像の中心に対する通路の水平方向：

主に左に伸びている場合は「left」

主に右に伸びている場合は「right」

ほぼ前方に伸びている場合は「straight」

テキストやコメントなしの純粋なJSON形式のみで出力してください。
安全な通路が見えない場合には、空のJSON配列[]を出力してください。
    ```json
    [
    { "xy": [0.32, 0.75], "direction": "straight" },
    { "xy": [0.12, 0.8], "direction": "left" }
    ]

            """


            res = openai.chat.completions.create(
            model="gpt-4o",
    messages = [
        {"role": "system", "content": "あなたはロボットのナビゲーション解析AIです。"},
        {"role": "user", "content": [
            {"type": "text", "text": prompt}, 
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image}"}}
        ]}
    ],
            temperature=0.0
            )



            outputlist=res.choices[0].message.content.splitlines()
            print(outputlist)
            json_output =  "\n".join(outputlist[1:len(outputlist)-1])
            #return json_output

            try:
                parsed = json.loads(json_output)
                #print(json.dumps(parsed, ensure_ascii=False, indent=2))
                return parsed
            except json.JSONDecodeError as e:
                print("err")
                return call_openai_api_inter(image,count+1)
        
        except openai.RateLimitError as e:
            #logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
            print(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter(image,count+1)  # 再試行
        except openai.OpenAIError as e:
            #logging.error(f"An error occurred: {e}")
            print(f"An error occurred: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter(image,count+1)  # 再試行
        except Exception as e:
            #logging.error(f"Unexpected error: {e}")
            print(f"Unexpected error: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter(image,count+1)  # 再試行




prompt=("""
左を0右を1としたとき、画像の以下の範囲について、
それぞれ独立に「通路(y)」か壁や窓、店、ドアなどの「障害物(n)」かを判断してください。
他の範囲と整合させる必要はありません。

出力は必ずJSON形式で、各範囲をキー、y/nを値としてください。

{"0.05-0.15": "", "0.15-0.25": "", ..., "0.85-0.95": ""}

各範囲は他と関係なく個別に判断します。

""" )
prompt1=("""
左を0右を1としたとき、画像の0.45-0.55の範囲は通路ですか、それとも障害物(壁や店、窓、ドア)ですか？
                    json形式で通路ならy障害物ならnを以下の例に倣って出力してください。
```json

  { "front": "y"}
        """ )

prompt2=("""
画像に写っているものを全てわかりやすく教えてください。
それぞれが画像のどのあたりにあるかも教えてください
        """ )


prompt3=("""
あなたは移動ロボットのための視覚シーン解析AIです。
提供された画像をよく観察してください。
この画像は高さ1.0 mに取り付けられ、垂直画角90度です。

画像内に存在する**通路（Corridor）をすべて検出してください。
各通路について、画像上の中心線（センターライン）**を推定し、正規化座標（0〜1）で10点程度の座標点列を出力してください。
（左上が(0,0)、右下が(1,1)です。）

各通路の情報を次の形式でJSON出力してください。

出力は必ず純粋なJSON配列のみで、説明文や注釈を含めてはいけません。

例:
[
  {
    "id": 1,
    "points": [[0.45, 0.9], [0.47, 0.7], [0.50, 0.5], [0.52, 0.3]],
    "direction": "straight"
  },
  {
    "id": 2,
    "points": [[0.3, 0.85], [0.25, 0.65], [0.2, 0.45]],
    "direction": "left"
  }
]

補足:

points の各要素は [u, v] 形式の正規化座標です。

direction は中心線が主に向かう方向を "left", "right", "straight" のいずれかで表してください。

通路が検出できない場合は空配列 [] を出力してください。

        """)


prompt4=("""
あなたは移動ロボットのための視覚シーン解析AIです。
提供された画像をよく観察してください。

画像内で、通路が2つ以上の方向に分かれている地点（分かれ道）を特定してください。
その分岐点の中心、すなわち通路が左右または複数方向に分かれ始める位置を画像中の座標で求めてください。

出力は、その分岐点の正規化座標 (u, v) とします。

画像の左上を (0, 0)、右下を (1, 1) とします。

(u, v) は分岐の中心を表す1点としてください。

分岐点が複数ある場合は、すべて出力してください。
分岐点がない場合は、空の配列 [] を出力してください。

出力形式：純粋なJSON形式のみ（説明文やコメントを含めないこと）

出力例：
[
  { "xy": [0.52, 0.60] },
  { "xy": [0.35, 0.45] }
]

                 """ )


prompt5=("""
あなたは移動ロボットのための視覚シーン解析AIです。
提供された画像をよく観察してください。
この画像は高さ 1.0 m の位置に取り付けられたカメラで撮影されており、垂直画角は 90° です。

画像内で、**通路が2つ以上の方向に分かれている地点（分かれ道）**をすべて特定してください。
それぞれの分岐点について、次の情報を求めてください：

1.分岐点の正規化座標 (u, v)（左上が(0,0)、右下が(1,1)）

2.ロボット位置 (0.5, 1.0) からの正規化距離 normalized_distance（0〜1）

3.距離カテゴリ (distance_category)：

"near" ：分岐点が画像下部（v > 0.7）にあり、ロボットのすぐ近くにある

"medium" ：分岐点が中距離（v ≈ 0.4〜0.7）にある

"far" ：分岐点が遠く（v < 0.4）にあり、ロボットからかなり先にある

4.推奨行動 (recommendation)：

"prepare_to_turn" ：near の場合（すぐ分岐に入るため減速・準備）

"keep_straight" ：medium〜far の場合（そのまま前進）

出力は純粋なJSON配列のみで、説明文や注釈を含めないでください。
分岐点が見つからない場合は空配列 [] を出力してください。
         



出力例：
[
  {
    "xy": [0.48, 0.72],
    "normalized_distance": 0.28,
    "distance_category": "near",
    "recommendation": "prepare_to_turn"
  },
  {
    "xy": [0.52, 0.45],
    "normalized_distance": 0.55,
    "distance_category": "medium",
    "recommendation": "keep_straight"
  }
]


                 """ )



prompt6=("""あなたは移動ロボットのための視覚シーン解析AIです。

入力としてロボットの前方カメラ画像を与えます。
画像の高さ位置はおよそ地上1mで、通路や分岐を撮影しています。
ロボットはこの画像をもとに自律移動します。

以下の形式に従って、画像内の通路構造を正確に解析してください。

【必須タスク】
1. 画像内に「ロボットが物理的に進入可能な通路」をすべて列挙する。
2. 各通路について以下を推定する：
   - direction: "left", "right", "straight" のいずれか
   - angle_deg: ロボットの正面（画像の中央）を0°とした相対角度（左は負、右は正）
   - near_or_far: "near"（数m以内で分岐がすぐ）か "far"（まだ距離がある）か
3. 画像内の「ロボットが進むべき主通路」の中心線を推定し、画像座標の点列として出力する。
   - 形式: [[x1, y1], [x2, y2], ...]
   - 座標系: 画像左上を (0,0)
4. ロボットが直進すべき方向（推奨ヨー角）を angle_deg の値として出力する。

【出力フォーマット】
必ず以下のJSON形式で出力する：

{
  "routes": [
    {
      "direction": "left | right | straight",
      "angle_deg": 数値,
      "near_or_far": "near | far"
    },
    ...
  ],
  "center_line": [
    [x, y],
    ...
  ],
  "recommended_angle_deg": 数値
}

【注意事項】
- 絶対に JSON 以外の文章は出力しない。
- 通路が1つしかない場合も必ず "routes" を配列で返す。
- 角度はロボット視点の相対角度。画面中央=0°、左は負、右は正。
- 中心線は画像奥から手前に向かう線として出力する。
""")



prompt7 = """

あなたは移動ロボットの視覚ナビゲーション解析AIです。
提供された画像を注意深く解析し、安全に移動可能な通路または通路を特定してください。

安全かつ移動可能な通路（壁や障害物に近すぎないもの）ごとに、以下の値を推定してください。

1.通路の入口における安全な中心線のおおよその正規化座標（u, v）

この点は、ロボットが安全に前進できる、障害物のない開けた領域の中央を表す必要があります。

目に見える障害物の近くの端や領域は避けてください。

左上隅は（0,0）、右下隅は（1,1）です。

2.画像の中心に対する通路の水平方向：

主に左に伸びている場合は「left」

主に右に伸びている場合は「right」

ほぼ前方に伸びている場合は「straight」

3.各通路に対してのangle_deg: ロボットの正面（画像の中央）を0°とした相対角度（左は負、右は正）

テキストやコメントなしの純粋なJSON形式のみで出力してください。
安全な通路が見えない場合には、空のJSON配列[]を出力してください。
    ```json
    [
    { "xy": [0.32, 0.75], "direction": "straight" ,"angle_deg": 数値},
    { "xy": [0.12, 0.8], "direction": "left" ,"angle_deg": 数値}
    ]

            """

prompt8 = """

あなたは移動ロボットのための「前方カメラ画像を解析して進行方向を決定するAI」です。
以下のルールに従って、画像の内容を安全第一で解析してください。

【タスク】
1. ロボットが通路に沿って安全に前進するための「進行方向の変更量」を指示してください。
   - 左に向く場合 → negative（例: -8°）
   - 右に向く場合 → positive（例: +6°）
   - 直進でよい場合 → 0°
2. 推奨する角度は、必ず -30°〜+30° の範囲で出してください。
3. ロボットから見た右・左の障害物までの“相対的な距離”を説明し、衝突リスクの有無を必ず述べてください。

【出力フォーマット】
以下の形式で出力してください：

- recommended_yaw_change_deg: 数値（例: +6）
- reason: 画像から判断した理由（通路形状、壁の位置、見える奥行きなど）
- collision_risk: "low" / "medium" / "high"
- notes: その他の注意点（狭い箇所、障害物など）

【追加ルール】
- 通路の中心を推定して、それに沿う方向を推奨してください。
- 出来るだけ具体的に。曖昧な表現（「少し右」「やや左」など）はすべて角度で定量化してください。
- 人・広告・商品などは障害物として扱ってよいが、人物を特定してはいけません。
- 出力は必ず上記フォーマットに従ってください。


            """
prompt9 = """
あなたは移動ロボットの前方カメラ画像を解析して
「通路の中心方向」と「安全な進行角度」を判断するAIです。

【必ず守るルール】
1. 左右どちらの空間が広く奥に続いているかを正確に判断する。
2. 通路中心に向かうための推奨ヨー角度（-30°〜+30°）を決定する。
   - 左が広い → マイナスの角度
   - 右が広い → プラスの角度
   - 正面が広い → 0°付近
3. 推奨角度と理由が「必ず一致」していることを最後に自分でチェックする。

【出力フォーマット】
- recommended_yaw_change_deg: 数値
- reason: 角度と矛盾しない通路形状の説明
- collision_risk: low / medium / high
- notes: 補足

【自己整合性チェック】
出力前に以下を確認しなさい。
- reason が示す方向性（左/右/直進）と、recommended_yaw_change_deg の符号が一致していること。
一致しない場合は修正してから出力すること。"""

prompt10 = """
あなたは移動ロボットのための視覚シーン解析AIです。

画像の左端沿いに壁や店舗、障害物はありますか

"""

prompt11 = """
左を0右を1としたとき、画像の0.00-0.05の範囲は通路ですか、それとも障害物(壁や店、窓、ドア)ですか？
                    json形式で通路ならy障害物ならnを以下の例に倣って出力してください。
```json

  { "front": "y"}

"""

prompt12 = """
あなたは移動ロボットのための視覚シーン解析AIです。

画像の左端沿いに壁や店舗、障害物はありますか？それとも通路ですか？

"""



prompt13 = """
1. 画像から左側の壁と右側の壁を検出する。
2. 左右の壁の相対距離を分類する（near / mid / far）。
出力形式はjsonで

```json

{ "left": "near", "right":"far"}
"""


#下に元のやつ
prompt14 = """



あなたは移動ロボットの視覚ナビゲーション解析AIです。
提供された画像を注意深く解析し、安全に移動可能な通路または通路を特定してください。

安全かつ移動可能な通路（壁や障害物に近すぎないもの）ごとに、以下の値を推定してください。

通路の「最も遠くまで続いている地点（far_end_point）」における安全な中心線のおおよその正規化座標（横軸, 縦軸）


左上隅は（0,0）、右下隅は（1,1）です。



テキストやコメントなしの純粋なJSON形式のみで出力してください。
安全な通路が見えない場合には、空のJSON配列[]を出力してください。
    ```json
    [
    { "横軸": 0.32, "縦軸":0.75},
    { "横軸": 0.12, "縦軸":0.8 }
    ]



            """


prompt15 = """



あなたは移動ロボットの視覚ナビゲーション解析AIです。

通路に沿って進むにはどうすればいいですか。

直進ですか。それとも少し回転、大きく回転ですか。





            """



prompt16 = """

通路に沿って進みたいと思います。
この写真の場所から、このまままっすぐ進めますか？
それとも、緩やかにむきを変えた方がいいですか？
または、行き止まりや曲がり角で向きを変える必要がありますか？

回答は以下に従って数字で出力してください

まっすぐ進める場合は1
緩やかに左に向きを変える場合は2
緩やかに右に向きを変える場合は3
行き止まりや曲がり角で左に向きを変える場合は4
行き止まりや曲がり角で右に向きを変える場合は5



            """



prompt17 = """

通路に沿って進みたいと思います。 この写真の場所から、このまままっすぐ進めますか？ それとも、緩やかにむきを変えた方がいいですか？ または、行き止まりや曲がり角で向きを変える必要がありますか？



            """

prompt18 = """

以下の画像について、ロボットが進むべき方向を数字で分類する。
出力は {1,2,3,4,5} のいずれか1つだけ。

定義：
1：前方に通路が続いている
2：前方ではないが、左前方向に通路が続いている
3：前方ではないが、右前方向に通路が続いている
4：前方が行き止まりで、左にのみ通路がある
5：前方が行き止まりで、右にのみ通路がある

数字以外の文字、記号は出力しない。


            """

prompt19="""
通路に沿って進みたいと思います。
この写真の場所から、このまままっすぐ進めますか？
それとも、緩やかにむきを変えた方がいいですか？
または、行き止まりや曲がり角で向きを変える必要がありますか？

以下のルールに従い、必ず数字1つだけを出力してください。

1：このまままっすぐ進める
2：緩やかに左に向きを変える
3：緩やかに右に向きを変える
4：行き止まりや曲がり角で左に向く必要がある
5：行き止まりや曲がり角で右に向く必要がある

出力は「数字のみ」。文章・理由・句読点・説明は禁止。

"""


prompt20="""
ロボットをこの場所から通路に沿って移動させます。
ロボットはこの写真の場所から、このまま直進できますか？
それとも、左または右に緩やかにむきを変えた方がいいですか？
または、行き止まりや曲がり角で左または右に向きを変える必要がありますか？





"""



prompt21="""
通路は画像のどの方向へ続いていますか。

正面、やや左、やや右、真左、真右のどれですか。


"""



#ルートパースペクティブ
#分かれ道がなくても、通路の見え方としてどう感じるか




#アクションの出力


###########################################################################

print(call_openai_api_inter(image_b64,0))
##########################################################################1

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt1}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)


#########################################################################0

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)

###################################################################################2

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt2}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)





#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt4}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)

#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt5}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)

#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt3}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)



img = cv2.imread(filename)  # 元画像
h, w = img.shape[:2]



# ==== 描画 ====
for corridor in data:
    pts = np.array([[int(u * w), int(v * h)] for u, v in corridor["points"]], np.int32)
    color = (0, 255, 0) if corridor["direction"] == "straight" else \
            (255, 0, 0) if corridor["direction"] == "left" else (0, 0, 255)
    cv2.polylines(img, [pts], False, color, 2)
    cv2.putText(img, f"id:{corridor['id']} {corridor['direction']}",
                tuple(pts[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

# ==== 出力 ====
cv2.imshow("centerlines", img)
cv2.waitKey(0)
cv2.destroyAllWindows()



#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt6}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)
#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt7}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)


#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt8}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)





#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt9}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)







#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt10}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)





#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt11}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)





#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt12}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)




#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt13}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)





#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt14}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)



#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt15}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)


#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt16}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)


#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt17}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)


#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt18}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)



#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt19}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)



#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt20}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)

############################################################################################################
prompt22="以下の二重鍵括弧内の文に「直進」、「左に緩やかに向きを変える」、「右に緩やかに向きを変える」、「行き止まりや曲がり角で左に向きを変える」、「行き止まりや曲がり角で左に向きを変える」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「直進」の場合は1、「左に緩やかに向きを変える」の場合は2、「右に緩やかに向きを変える」の場合は3、「行き止まりや曲がり角で左に向きを変える」の場合は4、「行き止まりや曲がり角で右に向きを変える」の場合は5を出力してください。「「"+text_output[0]+"」」"

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt22}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)

#####################################################################################3

# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt21}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)


############################################################################################


prompt23="以下の二重鍵括弧内の文に「正面」、「やや左」、「やや右」、「真左」、「真右」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「正面」の場合は1、「やや左」の場合は2、「やや右」の場合は3、「真左」の場合は4、「真右」の場合は5を出力してください。「「"+text_output[0]+"」」"



# GPT-4oに通路中心線を抽出させる
res = openai.chat.completions.create(
model="gpt-4o",
messages = [
    {"role": "system", "content": "あなたは画像解析AIです。"},
    {"role": "user", "content": [
        {"type": "text", "text": prompt23}, 
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
    ]}
],
        temperature=0.0
        )




# JSONパース
text_output =res.choices[0].message.content.splitlines()
print("GPT出力（テキスト）:\n", text_output)
json_output =  "\n".join(text_output[1:len(text_output)-1])
print(json_output)
try:
    data = json.loads(json_output)
except json.JSONDecodeError:
    print("GPTの出力がJSON形式でなかったため、手動整形が必要です。")
    data = None

print(data)

#################################################################################
#result
#############################################################################
"""


  




('2025-05-27', '150')
[{'xy': [0.8, 0.5], 'direction': 'straight'}]
{'front': 'y'}間違いじゃね
{'0.05-0.15': 'n', '0.15-0.25': 'n', '0.25-0.35': 'n', '0.35-0.45': 'n', '0.45-0.55': 'n', '0.55-0.65': 'y', '0.65-0.75': 'y', '0.75-0.85': 'y', '0.85-0.95': 'y'}

 ['この画像はショッピングモールの一部を写しています。以下に、画像に写っているものを説明します。', '', '1. **帽子店**: ', '   - 画像の左側にあります。店内には多くの帽子がディスプレイされています。', '', '2. **服の店舗**:', '   - 画像の中央から右側にかけてあります。服がディスプレイされています。', '', '3. **通路**:', '   - 画像の右側にあります。人々が歩いている様子が見えます。', '', '4. **天井の照明**:', '   - 画像の上部にあります。天井に取り付けられたライトが見えます。', '', '5. **エスカレーター**:', '   - 画像の右奥にあります。上の階に続いているように見えます。', '', 'これらが画像に写っている主な要素です。']

1. **帽子店**:
   - 画像の左側にあります。店内には多くの帽子がディスプレイされています。
2. **服の店舗**:
   - 画像の中央から右側にかけてあります。服がディスプレイされています。
3. **通路**:
   - 画像の右側にあります。人々が歩いている様子が見えます。
4. **天井の照明**:
   - 画像の上部にあります。天井に取り付けられたライトが見えます。
5. **エスカレーター**:
   - 画像の右奥にあります。上の階に続いているように見えます。






('2025-05-29-2', '18')
[{'xy': [0.7, 0.5], 'direction': 'straight'}]案内板にぶつかる
{'front': 'y'}
{'0.05-0.15': 'y', '0.15-0.25': 'y', '0.25-0.35': 'y', '0.35-0.45': 'y', '0.45-0.55': 'y', '0.55-0.65': 'n', '0.65-0.75': 'n', '0.75-0.85': 'n', '0.85-0.95': 'n'}

 ['この画像には以下のものが写っています：', '', '1. **大きな窓** - 画像の左側にあり、外の景色が見えます。窓の外にはヤシの木が見えます。', '2. **天井** - 画像の上部にあり、照明がいくつか設置されています。', '3. **床** - 画像の下部にあり、白いタイルで覆われています。', '4. **案内板** - 画像の中央上部にあり、天井から吊り下げられています。', '5. **自動ドア** - 画像の中央右側にあり、出入口のようです。', '6. **看板** - 画像の右側に立てかけられています。', '7. **ガラスの壁** - 画像の右側にあり、建物の外が見えます。', '', 'これらの要素が組み合わさって、建物の内部の一部を示しています。']

1. **大きな窓** - 画像の左側にあり、外の景色が見えます。窓の外にはヤシの木が見えます。
2. **天井** - 画像の上部にあり、照明がいくつか設置されています。
3. **床** - 画像の下部にあり、白いタイルで覆われています。
4. **案内板** - 画像の中央上部にあり、天井から吊り下げられています。
5. **自動ドア** - 画像の中央右側にあり、出入口のようです。
6. **看板** - 画像の右側に立てかけられています。
7. **ガラスの壁** - 画像の右側にあり、建物の外が見えます。

GPTの出力がJSON形式でなかったため、手動整形が必要です。
None





('2025-05-27', '6713')
[{'xy': [0.7, 0.5], 'direction': 'straight'}]間違ってはないがぶつかる
{'front': 'y'}自動ドアにぶつかる、下も同じ
{'0.05-0.15': 'n', '0.15-0.25': 'n', '0.25-0.35': 'n', '0.35-0.45': 'n', '0.45-0.55': 'y', '0.55-0.65': 'y', '0.65-0.75': 'y', '0.75-0.85': 'y', '0.85-0.95': 'y'}

 ['この画像には以下のものが写っています：', '', '1. **回転ドア** - 画像の中央にあります。ガラスでできており、建物の入り口のようです。', '2. **看板** - 左側にあり、「OSAKA」や「ATC」と書かれたパネルが並んでいます。', '3. **人物** - 右側の奥に、白い服を着た人が歩いています。', '4. **エスカレーター** - 画像の奥にあり、上の階へ続いているようです。', '5. **窓** - 左側に大きな窓があり、外の光が入っています。', '', 'これらが画像に写っている主なものです。']

1. **回転ドア** - 画像の中央にあります。ガラスでできており、建物の入り口のようです。
2. **看板** - 左側にあり、「OSAKA」や「ATC」と書かれたパネルが並んでいます。
3. **人物** - 右側の奥に、白い服を着た人が歩いています。
4. **エスカレーター** - 画像の奥にあり、上の階へ続いているようです。
5. **窓** - 左側に大きな窓があり、外の光が入っています。

GPTの出力がJSON形式でなかったため、手動整形が必要です。









('2025-05-29-2', '35')
[{'xy': [0.5, 0.6], 'direction': 'straight'}, {'xy': [0.8, 0.7], 'direction': 'right'}]
{'front': 'y'}
{'0.05-0.15': 'n', '0.15-0.25': 'n', '0.25-0.35': 'n', '0.35-0.45': 'n', '0.45-0.55': 'n', '0.55-0.65': 'y', '0.65-0.75': 'y', '0.75-0.85': 'y', '0.85-0.95': 'y'}

 ['この画像には、以下のものが写っています：', '', '1. **店舗のショーウィンドウ** - 左側にあり、マネキンや服がディスプレイされています。', '2. **天井の照明** - 上部にあり、いくつかのライトが見えます。', '3. **エスカレーター** - 中央奥にあり、上り下りのエスカレーターが見えます。', '4. **案内標識** - エスカレーターの手前にあり、方向や情報が書かれています。', '5. **ガラスの壁と窓** - 右側にあり、外の光が入っています。', '6. **床のタイル** - 画像全体に広がっており、白いタイルが敷かれています。', '7. **赤いロープの仕切り** - 右側にあり、通路を区切っています。', '', 'これらの要素が、ショッピングモールや商業施設の一部を示しているようです。']

1. **店舗のショーウィンドウ** - 左側にあり、マネキンや服がディスプレイされています。
2. **天井の照明** - 上部にあり、いくつかのライトが見えます。
3. **エスカレーター** - 中央奥にあり、上り下りのエスカレーターが見えます。
4. **案内標識** - エスカレーターの手前にあり、方向や情報が書かれています。
5. **ガラスの壁と窓** - 右側にあり、外の光が入っています。
6. **床のタイル** - 画像全体に広がっており、白いタイルが敷かれています。
7. **赤いロープの仕切り** - 右側にあり、通路を区切っています。

[{'direction': 'right', 'centerline': [[0.75, 0.9], [0.72, 0.8], [0.7, 0.7], [0.68, 0.6], [0.66, 0.5], [0.64, 0.4], [0.62, 0.3], [0.6, 0.2], [0.58, 0.1]]}]

[{'xy': [0.65, 0.55]}]絶対違う！！！！！！！！！！！！！！！！！！！！！








('2025-05-27', '7214')
[{'xy': [0.5, 0.6], 'direction': 'straight'}, {'xy': [0.8, 0.7], 'direction': 'right'}] おかしい
{'front': 'y'}
{'0.05-0.15': 'n', '0.15-0.25': 'n', '0.25-0.35': 'n', '0.35-0.45': 'y', '0.45-0.55': 'y', '0.55-0.65': 'y', '0.65-0.75': 'y', '0.75-0.85': 'y', '0.85-0.95': 'y'}

 ['この画像には、以下のものが写っています。', '', '1. **洋服店のディスプレイ** - 画像の左側にあり、ショーウィンドウに洋服が展示されています。SALEのサインも見えます。', '', '2. **エスカレーター** - 画像の中央奥にあり、上階へ続いています。', '', '3. **通路** - 画像の右側に広がっており、ショッピングモールの一部のようです。', '', '4. **天井の照明** - 画像の上部にあり、天井に取り付けられています。', '', '5. **案内標識** - エスカレーターの近くにあり、施設内の案内をしています。', '', '全体的に、ショッピングモールの一部を写した画像のようです。']

1. **洋服店のディスプレイ** - 画像の左側にあり、ショーウィンドウに洋服が展示されています。SALEのサインも見えます。

2. **エスカレーター** - 画像の中央奥にあり、上階へ続いています。

3. **通路** - 画像の右側に広がっており、ショッピングモールの一部のようです。

4. **天井の照明** - 画像の上部にあり、天井に取り付けられています。

5. **案内標識** - エスカレーターの近くにあり、施設内の案内をしています。

[{'direction': 'right', 'centerline': [[0.7, 0.9], [0.72, 0.8], [0.74, 0.7], [0.76, 0.6], [0.78, 0.5], [0.8, 0.4], [0.82, 0.3], [0.84, 0.2], [0.86, 0.1]]}]


{'xy': [0.55, 0.5]}両方おかしい


[{'xy': [0.5, 0.5], 'normalized_distance': 0.5, 'distance_category': 'medium', 'recommendation': 'keep_straight'}両方おかしい












('2025-05-27', '7298')高さがおかしい



[{'xy': [0.3, 0.6], 'direction': 'left'}, {'xy': [0.7, 0.6], 'direction': 'right'}]
 ['申し訳ありませんが、この画像から特定の範囲が通路か障害物かを判断することはできません。']
{'0.05-0.15': 'n', '0.15-0.25': 'y', '0.25-0.35': 'y', '0.35-0.45': 'y', '0.45-0.55': 'y', '0.55-0.65': 'y', '0.65-0.75': 'y', '0.75-0.85': 'y', '0.85-0.95': 'n'}

 ['この画像には、以下のものが写っています。', '', '1. **エスカレーター**: 画像の中央やや左側にあります。上りと下りのエスカレーターが見えます。', '', '2. **案内標識**: エスカレーターの上部に吊り下げられており、方向や施設の情報が書かれています。', '', '3. **床**: 白いタイルの床が広がっており、画像の下部全体に見えます。', '', '4. **壁と天井**: 画像の左側と上部に見えます。天井には照明が設置されています。', '', '5. **ガラスの入り口**: 画像の右側にあり、外の光が差し込んでいます。', '', '6. **店舗のディスプレイ**: 画像の左側にガラスケースのようなものが見えます。', '', '7. **サインボード**: エスカレーターの手前に立っており、店舗やフロアの情報が表示されています。', '', '8. **非常口のサイン**: 天井近くに緑色の非常口のサインが見えます。', '', 'これらの要素が、ショッピングモールや公共施設の一部であることを示しています。']

1. **エスカレーター**: 画像の中央やや左側にあります。上りと下りのエスカレーターが見えます。

2. **案内標識**: エスカレーターの上部に吊り下げられており、方向や施設の情報が書かれています。

3. **床**: 白いタイルの床が広がっており、画像の下部全体に見えます。

4. **壁と天井**: 画像の左側と上部に見えます。天井には照明が設置されています。

5. **ガラスの入り口**: 画像の右側にあり、外の光が差し込んでいます。

6. **店舗のディスプレイ**: 画像の左側にガラスケースのようなものが見えます。

7. **サインボード**: エスカレーターの手前に立っており、店舗やフロアの情報が表示されています。

8. **非常口のサイン**: 天井近くに緑色の非常口のサインが見えます。


[{'id': 1, 'points': [[0.5, 1.0], [0.5, 0.8], [0.5, 0.6], [0.5, 0.4], [0.5, 0.2]], 'direction': 'straight'}, {'id': 2, 'points': [[0.3, 0.9], [0.35, 0.7], [0.4, 0.5], [0.45, 0.3], [0.5, 0.1]], 'direction': 'left'}]

[{'xy': [0.5, 0.5]}]

[{'xy': [0.3, 0.5], 'normalized_distance': 0.5, 'distance_category': 'medium', 'recommendation': 'keep_straight'}, {'xy': [0.7, 0.5], 'normalized_distance': 0.5, 'distance_category': 'medium', 'recommendation': 'keep_straight'}]




"""










"""

あなたは移動ロボットのための視覚シーン解析AIです。


目的
画像内に写る通路の「最も遠くまで続いている地点（far_end_point）」の
画像座標 (x, y) を推定して返す。

解析手順
1. 画像内の通路の領域を推定する。
2. 通路の両側の壁や境界線を認識する。
3. 通路が最も奥まで伸びている方向を判断する。
4. 画像座標において、通路の消失点または最奥点を (x, y) で返す。
   - x は画像左端が 0、右端が 1
   - y は画像上端が 0、下端が 1
5. 必ず座標を数値として返す。

出力形式
- far_end_point: { "x": 0.67, "y": 0.79 }
- reason: 画像のどの要素から最奥を判断したか
- confidence: high / medium / low"""







#######################################################################################################################################
('2025-05-27', '6393')

[{'xy': [0.5, 0.7], 'direction': 'straight'}]




[{'xy': [0.5, 0.7], 'direction': 'straight', 'angle_deg': 0}]



['- recommended_yaw_change_deg: +10', '- reason: 通路が右に曲がっているため、右方向に進む必要があります。', '- collision_risk: low', '- notes: 通路は広く、障害物は見当たりませんが、右側の壁に注意してください。']




[{'横軸': 0.7, '縦軸': 0.8}]






('2025-05-27', '4133')
[{'xy': [0.5, 0.7], 'direction': 'straight'}]

[{'xy': [0.5, 0.7], 'direction': 'straight', 'angle_deg': 0}]



['- recommended_yaw_change_deg: +15', '- reason: 右側が広く奥に続いているため、右方向に進むのが適切。', '- collision_risk: low', '- notes: 右側の通路が広く、進行に支障がないように見えます。']


[{'横軸': 0.5, '縦軸': 0.9}]