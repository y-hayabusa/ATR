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
#imagenum="7679"#分かれ道
#imagenum="7709"#分かれ道
#imagenum="7789"#分かれ道 この下は最後のプロンプトでそこそこよさそう　　この画像はぶつかる


###################################################試してるもの
#imagenum="6387"#ゆる右　分岐無し
#['1. **通路の形状**:', '   - 通路は直線的に見えますが、画像の右側に向かって緩やかに曲がっているように見えます。窓のラインと床のタイルのパターンがその方向を示しています。', '', '2. **通路の詳細**:', '   - 通路は広く、床は白いタイルで覆われています。左側には大きな窓があり、外の景色が見えます。右側には壁があり、奥に進むとさらに続いているようです。', '', '3. **分岐の有無**:', '   - 画像内には明確な分岐は見当たりません。', '', '4. **分岐の詳細**:', '   - 分岐はないため、詳細はありません。通路はそのまま奥に続いているようです。']

#imagenum="161"#直線　分岐無し
#['1. **通路の形状**:', '   - 通路は直線的に見えます。画像の奥に向かってまっすぐ伸びており、特に曲がっている様子は見られません。', '', '2. **通路の詳細**:', '   - 通路はショッピングモールのような場所にあり、両側に店舗があります。左側には帽子や衣類を扱う店舗が見え、右側にはエスカレーターが見えます。床はタイル張りで、天井には照明が設置されています。', '', '3. **分岐の有無**:', '   - 画像内には明確な分岐は見られません。', '', '4. **分岐の詳細**:', '   - 分岐はないため、詳細な説明はありません。']

#imagenum="3212"#ゆる左　分岐無し
#正解5/10['1. **通路の形状**:', '   - 通路は緩やかに左に曲がっているように見えます。画像の左側に向かって通路が続いており、奥に向かって曲がっているように見えるためです。', '', '2. **通路の詳細**:', '   - 通路は広く、床はタイル張りです。右側にはガラスの回転ドアがあり、左側には大きな窓が並んでいます。天井には照明が設置されています。', '', '3. **分岐の有無**:', '   - 画像内には明確な分岐は見当たりません。', '', '4. **分岐の詳細**:', '   - 分岐はないため、詳細はありません。']
#ミス3/10['1. **通路の形状**:', '   - 通路は緩やかに右に曲がっています。画像の右側に曲がっている様子が見られます。', '', '2. **通路の詳細**:', '   - 通路は屋内にあり、床はタイル張りです。', '   - 左側には大きな窓があり、自然光が差し込んでいます。', '   - 右側には店舗の入り口が見えます。', '', '3. **分岐の有無**:', '   - 画像には明確な分岐は見られません。', '', '4. **分岐がある場合の詳細**:', '   - 分岐はないため、詳細はありません。']
#許容2/10['1. **通路の形状**:', '   - 通路は直線的で、奥に向かって続いています。画像の左側に沿って直線的に伸びている様子が見られます。', '', '2. **通路の詳細**:', '   - 通路は広く、床はタイル張りです。左側には大きな窓があり、自然光が差し込んでいます。右側には店舗の入り口が見えます。', '', '3. **分岐の有無**:', '   - 画像には明確な分岐は見られません。', '', '4. **分岐の詳細**:', '   - 分岐はないため、詳細はありません。', '', 'この通路はショッピングモールや商業施設の一部である可能性があります。']

#imagenum="4087"#ゆる左　分岐無し
#['1. **通路の形状**:', '   - 通路は緩やかに左に曲がっています。画像の左側に向かって壁がカーブしているのが見えるためです。', '', '2. **通路の詳細**:', '   - 通路は広く、床はタイル張りです。右側には大きな窓があり、自然光が入っています。左側には案内板やディスプレイが設置されています。', '', '3. **分岐の有無**:', '   - 画像内には明確な分岐は見当たりません。', '', '4. **分岐の詳細**:', '   - 分岐はないため、詳細はありません。', '', 'この通路は、ショッピングモールや公共施設の一部である可能性があります。']

#imagenum="4919"#bad ゆる右(本来はゆる左)

imagenum="2130"#ゆる左　分岐無し
#['1. **通路の形状**:', '   - 通路は緩やかに左に曲がっているように見えます。画像の左側に向かって奥行きがあり、壁が左にカーブしていることから判断できます。', '', '2. **通路の詳細**:', '   - 通路は広く、床はタイル張りです。右側にはガラスのドアがあり、左側には壁と店舗の入り口があります。天井には照明が設置されています。', '', '3. **分岐の有無**:', '   - 画像内には明確な分岐は見当たりません。', '', '4. **分岐の詳細**:', '   - 分岐はないため、詳細はありません。']
#imagenum="7622"
#imagenum="6344"#ゆる右　分岐無し
#['1. **通路の形状**:', '   - 通路は緩やかに右に曲がっています。画像の右側に向かって通路が続いている様子が見られます。', '', '2. **通路の詳細**:', '   - 通路は広く、床は白いタイルで覆われています。左側には大きな窓があり、外の景色が見えます。右側には壁があり、奥に進むとさらに続いているようです。', '', '3. **分岐の有無**:', '   - 画像内には明確な分岐は見られません。', '', '4. **分岐の詳細**:', '   - 分岐はないため、詳細はありません。通路は右に曲がりながら続いています。']


#imagenum="7303"#分岐
#[{'id': 1, 'direction': 'straight'}, {'id': 2, 'direction': 'right'}]


##########################################################

#した二つのプロンプトから数字で抽出したい

#imagenum="7800"#分かれ道
#imagenum="7815"#分かれ道

#imagenum="6349"
#imagenum="6393"

#imagenum="4133"
#imagenum="6632"


#bagname="2025-05-29-2"
#imagenum="37"#分かれ道imaiti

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

#            prompt = """
#あなたは通路理解のための視覚シーン解析AIです。
#人物については特定せずに、画像内の通路について以下の点を説明してください
#1.通路は直線か、緩やかに左または右に曲がっているか、左右へ曲がり角があるか、行き止まりか、根拠とともに教えてください
#2.通路について詳しく説明してください
#            """

            prompt="""
あなたは移動ロボットのための視覚シーン解析AIです。
提供された画像を観察し、ロボットが現在
「通路」か「広場（開けた空間）」のどちらにいるかを判断してください。

以下の観点を考慮してください：
- 左右に連続した壁や柱が存在するか
- 奥行き方向が明確に限定されているか
- 視野内の横方向の広がりの大きさ
- 天井や床の境界が平行に続いているか

出力は次の形式で答えてください：
- scene_type: corridor / open_space
- confidence: high / medium / low
- reason: 判断の根拠を簡潔に説明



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

def call_openai_api_inter2(image,count):#[{'xy': [0.25, 0.5], 'direction': 'left'}, {'xy': [0.75, 0.5], 'direction': 'right'}]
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

            prompt=("""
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

        """)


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

            text = res.choices[0].message.content
            start = text.find('{')
            end = text.rfind('}')
            if start == -1 or end == -1:
                rospy.logwarn("GPT did not return JSON object for branches. Returning empty list.")
                return []
            json_text = text[start:end+1]
            print(json.loads(json_text))

            try:
                parsed = json.loads(json_output)
                #print(json.dumps(parsed, ensure_ascii=False, indent=2))
                return parsed
            except json.JSONDecodeError as e:
                print("err")
                return call_openai_api_inter2(image,count+1)
        
        except openai.RateLimitError as e:
            #logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
            print(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter2(image,count+1)  # 再試行
        except openai.OpenAIError as e:
            #logging.error(f"An error occurred: {e}")
            print(f"An error occurred: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter2(image,count+1)  # 再試行
        except Exception as e:
            #logging.error(f"Unexpected error: {e}")
            print(f"Unexpected error: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter2(image,count+1)  # 再試行

def call_openai_api_inter3(image,count):#[{'xy': [0.25, 0.5], 'direction': 'left'}, {'xy': [0.75, 0.5], 'direction': 'right'}]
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

            prompt = ("""
あなたは移動ロボットのための視覚シーン解析AIです。
入力された画像を解析し、ロボットが通路に沿ってどの方向へ進むべきかを判断してください。

ロボットの進む方向は以下の7つに分類します。

1：正面に通路が続いている（直進する）
2：正面よりも左前方向が主方向となる通路が続いている（15°左へ進む）
3：正面よりも右前方向が主方向となる通路が続いている（15°右へ進む）
4：左方向が主方向となる通路が続いている（30°左へ進む）
5：右方向が主方向となる通路が続いている（30°右へ進む）
6：前方が行き止まりで、左方向にのみ通路がある（45°左へ進む）
7：前方が行き止まりで、右方向にのみ通路がある（45°右へ進む）

重要なルール：
- 出力は {1,2,3,4,5} のいずれか、数字1文字のみ。
- 理由・説明・文章・記号の追加は禁止。
- 必ず画像の通路構造に基づいて、もっとも妥当な1つを選択する。

上記ルールに従い、画像に対するロボットの進行方向を1つの数字で返してください。

"""
    )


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
                return call_openai_api_inter3(image,count+1)
        
        except openai.RateLimitError as e:
            #logging.warning(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
            print(f"Rate limit error occurred: {e}. Retrying after 60 seconds.")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter3(image,count+1)  # 再試行
        except openai.OpenAIError as e:
            #logging.error(f"An error occurred: {e}")
            print(f"An error occurred: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter3(image,count+1)  # 再試行
        except Exception as e:
            #logging.error(f"Unexpected error: {e}")
            print(f"Unexpected error: {e}")
            time.sleep(60)  # 60秒待機してから再試行
            return call_openai_api_inter3(image,count+1)  # 再試行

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

def path1r(image):
    print("do_path1")
    prompt="右側の通路は画像のどの方向へ続いていますか。正面、やや左、やや右、真左、真右のどれですか。"
    res=call_openai_image(image,prompt)[0]
    print(res)

    prompt="以下の二重鍵括弧内の文に「正面」、「やや左」、「やや右」、「真左」、「真右」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「正面」の場合は1、「やや左」の場合は2、「やや右」の場合は3、「真左」の場合は4、「真右」の場合は5を出力してください。「「"+res+"」」"
    res=call_openai_str(prompt)
    try:
        output=int(res[0])
        print(output)
        return output
    except ValueError:
        return path1r(image)

def path2r(image):
    print("do_path2")
    prompt="ロボットをこの場所から右側の通路に沿って移動させます。ロボットはこの写真の場所から、このまま直進できますか？それとも、左または右に緩やかにむきを変えた方がいいですか？または、行き止まりや曲がり角で左または右に向きを変える必要がありますか？"
    res=call_openai_image(image,prompt)[0]
    print(res)

    prompt="以下の二重鍵括弧内の文に「直進」、「左に緩やかに向きを変える」、「右に緩やかに向きを変える」、「行き止まりや曲がり角で左に向きを変える」、「行き止まりや曲がり角で左に向きを変える」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「直進」の場合は1、「左に緩やかに向きを変える」の場合は2、「右に緩やかに向きを変える」の場合は3、「行き止まりや曲がり角で左に向きを変える」の場合は4、「行き止まりや曲がり角で右に向きを変える」の場合は5を出力してください。「「"+res+"」」"
    res=call_openai_str(prompt)
    try:
        output=int(res[0])
        print(output)
        return output
    except ValueError:
        return path2r(image)
def path1(image):
    print("do_path1")
    prompt="通路は画像のどの方向へ続いていますか。正面、やや左、やや右、真左、真右のどれですか。"
    res=call_openai_image(image,prompt)[0]
    print(res)

    prompt="以下の二重鍵括弧内の文に「正面」、「やや左」、「やや右」、「真左」、「真右」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「正面」の場合は1、「やや左」の場合は2、「やや右」の場合は3、「真左」の場合は4、「真右」の場合は5を出力してください。「「"+res+"」」"
    res=call_openai_str(prompt)
    try:
        output=int(res[0])
        print(output)
        return output
    except ValueError:
        return path1(image)

def path2(image):
    print("do_path2")
    prompt="ロボットをこの場所から通路に沿って移動させます。ロボットはこの写真の場所から、このまま直進できますか？それとも、左または右に緩やかにむきを変えた方がいいですか？または、行き止まりや曲がり角で左または右に向きを変える必要がありますか？"
    res=call_openai_image(image,prompt)[0]
    print(res)

    prompt="以下の二重鍵括弧内の文に「直進」、「左に緩やかに向きを変える」、「右に緩やかに向きを変える」、「行き止まりや曲がり角で左に向きを変える」、「行き止まりや曲がり角で左に向きを変える」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「直進」の場合は1、「左に緩やかに向きを変える」の場合は2、「右に緩やかに向きを変える」の場合は3、「行き止まりや曲がり角で左に向きを変える」の場合は4、「行き止まりや曲がり角で右に向きを変える」の場合は5を出力してください。「「"+res+"」」"
    res=call_openai_str(prompt)
    try:
        output=int(res[0])
        print(output)
        return output
    except ValueError:
        return path2(image)

def path1l(image):
    print("do_path1")
    prompt="左側の通路は画像のどの方向へ続いていますか。正面、やや左、やや右、真左、真右のどれですか。"
    res=call_openai_image(image,prompt)[0]
    print(res)

    prompt="以下の二重鍵括弧内の文に「正面」、「やや左」、「やや右」、「真左」、「真右」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「正面」の場合は1、「やや左」の場合は2、「やや右」の場合は3、「真左」の場合は4、「真右」の場合は5を出力してください。「「"+res+"」」"
    res=call_openai_str(prompt)
    try:
        output=int(res[0])
        print(output)
        return output
    except ValueError:
        return path1l(image)

def path2l(image):
    print("do_path2")
    prompt="ロボットをこの場所から左側の通路に沿って移動させます。ロボットはこの写真の場所から、このまま直進できますか？それとも、左または右に緩やかにむきを変えた方がいいですか？または、行き止まりや曲がり角で左または右に向きを変える必要がありますか？"
    res=call_openai_image(image,prompt)[0]
    print(res)

    prompt="以下の二重鍵括弧内の文に「直進」、「左に緩やかに向きを変える」、「右に緩やかに向きを変える」、「行き止まりや曲がり角で左に向きを変える」、「行き止まりや曲がり角で左に向きを変える」の5つうちどれが含まれていますか。どれも含まれていない場合は0、「直進」の場合は1、「左に緩やかに向きを変える」の場合は2、「右に緩やかに向きを変える」の場合は3、「行き止まりや曲がり角で左に向きを変える」の場合は4、「行き止まりや曲がり角で右に向きを変える」の場合は5を出力してください。「「"+res+"」」"
    res=call_openai_str(prompt)
    try:
        output=int(res[0])
        print(output)
        return output
    except ValueError:
        return path2l(image)

def near_far(image): #{'left': 'far', 'right': 'near'}
    print("do_near_far")
    prompt = """
1. 画像から左側の壁と右側の壁を検出する。
2. 左右の壁の相対距離を分類する（near / mid / far）。
出力形式はjsonで

```json

{ "left": "near", "right":"far"}
"""
    res=call_openai_image(image,prompt)


    json_output =  "\n".join(res[1:len(res)-1])
    try:
        output=json.loads(json_output)
        print(output)
        return output
    except json.JSONDecodeError:
        return near_far(image)

def call_openai_api(image):
    res_count1={0:0,1:0,2:0,3:0,4:0,5:0}
    res_count2={0:0,1:0,2:0,3:0,4:0,5:0}
    while not rospy.is_shutdown():
        ans=path1(image)
        res_count1[ans]=res_count1[ans]+1
        if res_count1[ans]>=3:
            result1=ans
            break
    print("result_1="+str(result1))
    while not rospy.is_shutdown():
        ans=path2(image)
        res_count2[ans]=res_count2[ans]+1
        if res_count2[ans]>=3:
            result2=ans
            break
    print("result_2="+str(result2))

    res_count1={0:0,1:0,2:0,3:0,4:0,5:0}
    res_count2={0:0,1:0,2:0,3:0,4:0,5:0}
    while not rospy.is_shutdown():
        ans=path1r(image)
        res_count1[ans]=res_count1[ans]+1
        if res_count1[ans]>=3:
            result1=ans
            break
    print("result_1="+str(result1))
    while not rospy.is_shutdown():
        ans=path2r(image)
        res_count2[ans]=res_count2[ans]+1
        if res_count2[ans]>=3:
            result2=ans
            break
    print("result_2="+str(result2))

    res_count11={0:0,1:0,2:0,3:0,4:0,5:0}
    res_count21={0:0,1:0,2:0,3:0,4:0,5:0}
    while not rospy.is_shutdown():
        ans=path1l(image)
        res_count11[ans]=res_count11[ans]+1
        if res_count11[ans]>=3:
            result1=ans
            break
    print("result_1="+str(result1))
    while not rospy.is_shutdown():
        ans=path2l(image)
        res_count21[ans]=res_count21[ans]+1
        if res_count21[ans]>=3:
            result2=ans
            break
    print("result_2="+str(result2))
    
    if (result1,result2)==(2,3) or (result1,result2)==(3,2) or (result1,result2)==(4,5) or (result1,result2)==(5,4):
        result=1
    else:
        result=max(result1,result2)
        if result>=2:
            res_count_n_f={}
            while not rospy.is_shutdown():
                ans_json=near_far(image)
                ans=str(ans_json)
                if ans in res_count_n_f:
                    res_count_n_f[ans]=res_count_n_f[ans]+1
                else:
                    res_count_n_f[ans]=1

                if res_count_n_f[ans]>=3:
                    print("result_n_f="+ans)
                    break
            
            if (ans_json["left"]=="near")and((result==2)or(result==4)):
                result=1
            if (ans_json["right"]=="near")and((result==3)or(result==5)):
                result=1
        
    print("result_fin="+str(result))
    return result







#ルートパースペクティブ
#分かれ道がなくても、通路の見え方としてどう感じるか




#アクションの出力


###########################################################################
print(call_openai_api_inter(image_b64,9))
print(call_openai_api_inter2(image_b64,0))
print(call_openai_api_inter3(image_b64,0))
print(call_openai_api(image_b64))
##########################################################################1
