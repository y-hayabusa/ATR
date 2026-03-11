#!/usr/bin/env python

import openai
import base64



#
#            cd ./catkin_ws/src/ros_class_yoshizawa/src
#


#初期化
image_path12= 0
image_path11= 0
image_path10= 0
image_path9= 0
image_path8= 0
image_path7= 0
image_path6= 0
image_path5= 0
image_path4= 0
image_path3= 0
image_path2= 0
image_path1= 0
image_path0= 0




# 画像をbase64にエンコードする関数
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


# 画像のパス最後が交差点



#服屋手前から黒柱手前　言ってる
#image_path5= "../image/bag_image_2025-05-29-2_38.jpg"
#image_path4= "../image/bag_image_2025-05-29-2_37.jpg"
#image_path3= "../image/bag_image_2025-05-29-2_36.jpg"
#image_path2= "../image/bag_image_2025-05-29-2_35.jpg"
#image_path1= "../image/bag_image_2025-05-29-2_34.jpg"
#image_path0= "../image/bag_image_2025-05-29-2_33.jpg"





#エスカレータ横からマップギリまで　言ってる
#image_path4= "../image/bag_image_2025-05-27_1116.jpg"
#image_path3= "../image/bag_image_2025-05-27_1011.jpg"
#image_path2= "../image/bag_image_2025-05-27_481.jpg"
#image_path1= "../image/bag_image_2025-05-27_310.jpg"
#image_path0= "../image/bag_image_2025-05-27_190.jpg"




#マップぎりから黒柱前　黒柱が遠いけどあんまりかも
#image_path4= "../image/bag_image_2025-05-27_1900.jpg"
#image_path3= "../image/bag_image_2025-05-27_1760.jpg"
#image_path2= "../image/bag_image_2025-05-27_1460.jpg"
#image_path1= "../image/bag_image_2025-05-27_1400.jpg"
#image_path0= "../image/bag_image_2025-05-27_1350.jpg"


#不動産から交差点
#image_path12= "../image/2025-06-04_13.jpg"
#image_path11= "../image/2025-06-04_12.jpg"
#image_path10= "../image/2025-06-04_11.jpg"
#image_path9= "../image/2025-06-04_10.jpg"
#image_path8= "../image/2025-06-04_9.jpg"
image_path7= "../image/2025-06-04_8.jpg"
image_path6= "../image/2025-06-04_7.jpg"
image_path5= "../image/2025-06-04_6.jpg"
image_path4= "../image/2025-06-04_5.jpg"
image_path3= "../image/2025-06-04_4.jpg"
image_path2= "../image/2025-06-04_3.jpg"
image_path1= "../image/2025-06-04_2.jpg"
image_path0= "../image/2025-06-04_1.jpg"



#本屋からふぁみま、じゃん飲食　　すでに言ってる
#image_path9= "../image/2025-06-04-1_10.jpg"
#image_path8= "../image/2025-06-04-1_9.jpg"
#image_path7= "../image/2025-06-04-1_8.jpg"
#image_path6= "../image/2025-06-04-1_7.jpg"
#image_path5= "../image/2025-06-04-1_6.jpg"
#image_path4= "../image/2025-06-04-1_5.jpg"
#image_path3= "../image/2025-06-04-1_4.jpg"
#image_path2= "../image/2025-06-04-1_3.jpg"
#image_path1= "../image/2025-06-04-1_2.jpg"
#image_path0= "../image/2025-06-04-1_1.jpg"


#焼肉前からエスカ横
#image_path11= "../image/bag_image_2025-05-27_7802.jpg"
#image_path10= "../image/bag_image_2025-05-27_7690.jpg"
#image_path9= "../image/bag_image_2025-05-27_7510.jpg"
#image_path8= "../image/bag_image_2025-05-27_7308.jpg"
#image_path7= "../image/bag_image_2025-05-27_7241.jpg"
#image_path6= "../image/bag_image_2025-05-27_7055.jpg"
#image_path5= "../image/bag_image_2025-05-27_6905.jpg"
#image_path4= "../image/bag_image_2025-05-27_6828.jpg"
#image_path3= "../image/bag_image_2025-05-27_6720.jpg"
#image_path2= "../image/bag_image_2025-05-27_6564.jpg"
#image_path1= "../image/bag_image_2025-05-27_6412.jpg"
#image_path0= "../image/bag_image_2025-05-27_6182.jpg"



#服屋からやきにくへ　いまいちかも 一応ピンクの看板
#image_path4= "../image/bag_image_2025-05-29-1_63.jpg"
#image_path3= "../image/bag_image_2025-05-29-1_62.jpg"
#image_path2= "../image/bag_image_2025-05-29-1_55.jpg"
#image_path1= "../image/bag_image_2025-05-29-1_54.jpg"
#image_path0= "../image/bag_image_2025-05-29-1_53.jpg"


#服屋からやきにくへ　黒壁もしくははた、またはなんもなし
#image_path6= "../image/bag_image_19.jpg"
#image_path5= "../image/bag_image_16.jpg"
#image_path4= "../image/bag_image_14.jpg"
#image_path3= "../image/bag_image_12.jpg"
#image_path2= "../image/bag_image_10.jpg"
#image_path1= "../image/bag_image_8.jpg"
#image_path0= "../image/bag_image_7.jpg"



#服屋からやきにくへぐーぐる　　　　焼肉の看板
#image_path3= "../image/2025-06-19_1.jpg"
#image_path2= "../image/2025-06-19_2.jpg"
#image_path1= "../image/2025-06-19_3.jpg"
#image_path0= "../image/2025-06-19_4.jpg"


# 画像をbase64にエンコードする
if image_path0!=0:
    base64_image0 = encode_image(image_path0)
if image_path1!=0:
    base64_image1 = encode_image(image_path1)
if image_path2!=0:
    base64_image2 = encode_image(image_path2)
if image_path3!=0:
    base64_image3 = encode_image(image_path3)
if image_path4!=0:
    base64_image4 = encode_image(image_path4)
if image_path5!=0:    
    base64_image5 = encode_image(image_path5)
if image_path6!=0:    
    base64_image6 = encode_image(image_path6)
if image_path7!=0:    
    base64_image7 = encode_image(image_path7)
if image_path8!=0:    
    base64_image8 = encode_image(image_path8)
if image_path9!=0:    
    base64_image9 = encode_image(image_path9)
if image_path10!=0:    
    base64_image10 = encode_image(image_path10)
if image_path11!=0:    
    base64_image11 = encode_image(image_path11)
if image_path12!=0:    
    base64_image12 = encode_image(image_path12)




fin="["
for i in range(5):  # 3回繰り返し
    print(f"\n--- 認識 {i+1} 回目 ---")

    res = openai.chat.completions.create(
    model="gpt-4o",
    messages=[
        {
            "role": "system",
            "content": "日本語で返答してください。"
    #           "content": "please use Japanese."
        },
            {
                "role": "user",
                "content": [                
                    {"type": "text", "text": (                    
                        "以下の画像を順番に見てそれぞれに写っている人間を削除してください（1枚目が一番最初です）。"
                        "人間が前進して同様の順に人間削除済みの画像を時系列的にこれらの画像を見たとして"
                        #"10枚目の画像に写ってるもので道案内につかえそうな物のうちもっとも遠くから見えているものを教えてください。"
                        "8枚目の画像に写ってるものについてそれぞれ何枚目から何枚目までの画像に写っているか全て教えてください"
                        "答え方は簡潔にそのものと、それの具体的な文字、形、色などの特徴を(聞いた人が同一のものを頭の中で描けるように)教えてください。"
                        "それぞれについて何枚目の画像に写っているか写っている画像を全て教えてください"
                        #"それぞれについて画像をもとに同一のものが何個存在しているかも教えて。"
                      #  "それぞれについて認識の信頼度も教えて"
                       # "最後の画像においてどのあたりに写っているかも教えて"
#                        "最後の画像を撮った位置を他の画像に写ってるものを用いてわかりやすく説明してください"
                        )},
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image0}"}}, 
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image1}"}},
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image2}"}},
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image3}"}}, 
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image4}"}},
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image5}"}},
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image6}"}}, 
                    {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image7}"}},
                    #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image8}"}},
                    #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image9}"}}, 
                    #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image10}"}},
                    #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image11}"}},
                    #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image12}"}}                   
                ],
            },
    ],
    #temperature=0.0
    )
    #print(res)
    print(res.choices[0].message.content)



    fin=fin+" "+res.choices[0].message.content

fin=fin+"]"    

print("fin")
print(fin)


sum2="以下の文章に書かれている内容全てに対して簡潔に何が何枚目から何枚目に写っているかと、それぞれについて文章中に書かれている特徴を全て教えて。"+fin
res = openai.chat.completions.create(
model="gpt-4o",
messages=[
    {
        "role": "system",
        "content": "日本語で返答してください。"
#           "content": "please use Japanese."
    },
        {
            "role": "user",
            "content": [              {"type": "text", "text": sum2},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+sum2)
print("-------------------------------")
print("\n"+res.choices[0].message.content)


set=res.choices[0].message.content

#sumed="["+res.choices[0].message.content+"]"




set2="以下の文章から、何枚目から何枚目に写っているかという情報を削除して。"+set
res = openai.chat.completions.create(
model="gpt-4o",
messages=[
    {
        "role": "system",
        "content": "日本語で返答してください。"
#           "content": "please use Japanese."
    },
        {
            "role": "user",
            "content": [              {"type": "text", "text": set2},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+set2)
print("-------------------------------")
print("\n"+res.choices[0].message.content)


ob=res.choices[0].message.content



obyn="画像に以下の「"+ob+"」は写っていますか。写っているものだけ簡潔に列挙してそれぞれについて文章中に書かれている特徴を教えて、それ以外については何も出力しないで"


res = openai.chat.completions.create(
model="gpt-4o",
messages=[
    {
        "role": "system",
        "content": "日本語で返答してください。"
#           "content": "please use Japanese."
    },
        {
            "role": "user",
            "content": [                obyn,
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image0}"}}, 
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image1}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image2}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image3}"}}, 
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image4}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image6}"}}
                {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image7}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image9}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image11}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image12}"}},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+obyn)
print("-------------------------------")
print("\n"+res.choices[0].message.content)
obyned=res.choices[0].message.content











tryr="以下の文章から様々な場所にあるものまたは他の場所と区別がつきにくいもの、人が意識的に目を向けることが少ないもの、一般的なもの、期間限定のものを削除して。削除しないものだけをそのまま出力して。"+obyned
res = openai.chat.completions.create(
model="gpt-4o",
messages=[
    {
        "role": "system",
        "content": "日本語で返答してください。"
#           "content": "please use Japanese."
    },
        {
            "role": "user",
            "content": [              {"type": "text", "text": tryr},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+tryr)
print("-------------------------------")
print("\n"+res.choices[0].message.content)



tryed=res.choices[0].message.content



obrem="以下の文章から経路案内のランドマークとして不敵なものを削除してその理由を教えて。"+obyned
res = openai.chat.completions.create(
model="gpt-4o",
messages=[
    {
        "role": "system",
        "content": "日本語で返答してください。"
#           "content": "please use Japanese."
    },
        {
            "role": "user",
            "content": [              {"type": "text", "text": obrem},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+obrem)
print("-------------------------------")
print("\n"+res.choices[0].message.content)





cho="「"+tryed+"」"+"これらの内容は何枚目から何枚目に写っていますか。以下の文をもとに教えてください"+"「"+set+"」"
res = openai.chat.completions.create(
model="gpt-4o",
messages=[
    {
        "role": "system",
        "content": "日本語で返答してください。"
#           "content": "please use Japanese."
    },
        {
            "role": "user",
            "content": [              {"type": "text", "text": cho},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+cho)
print("-------------------------------")
print("\n"+res.choices[0].message.content)

rem=res.choices[0].message.content




max="以下の文章から、最も多くの枚数に写っているものを簡潔にそのものだけを出力して。(複数の場合は全て教えて)"+rem


res = openai.chat.completions.create(
model="gpt-4o",
messages=[
    {
        "role": "system",
        "content": "日本語で返答してください。"
#           "content": "please use Japanese."
    },
        {
            "role": "user",
            "content": [              {"type": "text", "text": max},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+max)
print("-------------------------------")
print("\n"+res.choices[0].message.content)


maxed=res.choices[0].message.content




yn="画像に以下の「"+maxed+"」は写っていますか"


res = openai.chat.completions.create(
model="gpt-4o",
messages=[
    {
        "role": "system",
        "content": "日本語で返答してください。"
#           "content": "please use Japanese."
    },
        {
            "role": "user",
            "content": [                yn,
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image0}"}}, 
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image1}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image2}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image3}"}}, 
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image4}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image6}"}}
                {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image7}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image9}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image11}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image12}"}},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+yn)
print("-------------------------------")
print("\n"+res.choices[0].message.content)



me="画像をもとに以下の「"+maxed+"」の各内容について色や形、大きさ、書かれている文字などについて具体的に詳しく説明して。その認識の信頼度についても教えて"


res = openai.chat.completions.create(
model="gpt-4o",
messages=[
    {
        "role": "system",
        "content": "日本語で返答してください。"
#           "content": "please use Japanese."
    },
        {
            "role": "user",
            "content": [                me,
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image0}"}}, 
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image1}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image2}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image3}"}}, 
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image4}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image6}"}}
                {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image7}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image9}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image11}"}},
                #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image12}"}},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+me)
print("-------------------------------")
print("\n"+res.choices[0].message.content)




