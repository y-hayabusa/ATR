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
#image_path7= "../image/2025-06-04_8.jpg"
#image_path6= "../image/2025-06-04_7.jpg"
#image_path5= "../image/2025-06-04_6.jpg"
#image_path4= "../image/2025-06-04_5.jpg"
#image_path3= "../image/2025-06-04_4.jpg"
#image_path2= "../image/2025-06-04_3.jpg"
#image_path1= "../image/2025-06-04_2.jpg"
#image_path0= "../image/2025-06-04_1.jpg"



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



#服屋からやきにくへ　いまいちかも
#image_path4= "../image/bag_image_2025-05-29-1_63.jpg"
#image_path3= "../image/bag_image_2025-05-29-1_62.jpg"
#image_path2= "../image/bag_image_2025-05-29-1_55.jpg"
#image_path1= "../image/bag_image_2025-05-29-1_54.jpg"
#image_path0= "../image/bag_image_2025-05-29-1_53.jpg"


#服屋からやきにくへ
image_path6= "../image/bag_image_19.jpg"
image_path5= "../image/bag_image_16.jpg"
image_path4= "../image/bag_image_14.jpg"
image_path3= "../image/bag_image_12.jpg"
image_path2= "../image/bag_image_10.jpg"
image_path1= "../image/bag_image_8.jpg"
image_path0= "../image/bag_image_7.jpg"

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
                        "7枚目の画像に写ってるものについてそれぞれ何枚目から何枚目までの画像に写っているか全て教えてください"
                        "答え方は簡潔にそのものと、それの具体的な文字形色などの特徴を教えてください。"
                        "それぞれについて何枚目の画像に写っているか写っている画像を全て教えてください"
                        "それぞれについて画像をもとに同一のものが何個存在しているかも教えて。"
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
                    #{"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image7}"}},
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


sum="以下の文章から、「認識できなかった」ことに関する内容を消して出力して"+fin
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
            "content": [              {"type": "text", "text": sum},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+sum)
print("-------------------------------")
print("\n"+res.choices[0].message.content)

sumed="["+res.choices[0].message.content+"]"


sum2="以下の文章から簡潔に何が何枚目から何枚目に写っているかだけを教えて。"+fin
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



num="以下の文章に書かれているものについて、経路案内のランドマークとして適切かどうか0から100の範囲でそれぞれに点数をつけた後で、入力画像をもとに点数を付けなおして、点数が変わった場合はその理由を教えてください。"+set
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
            "content": [              {"type": "text", "text": num},
                        {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image6}"}}, 
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+num)
print("-------------------------------")
print("\n"+res.choices[0].message.content)



numim="以下の文章に書かれているものについて、入力画像をもとに経路案内のランドマークとして適切かどうか0から100の範囲でそれぞれに点数をつけてください。"+set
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
            "content": [              {"type": "text", "text": numim},
                                      {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image6}"}}, 
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+numim)
print("-------------------------------")
print("\n"+res.choices[0].message.content)






setrem="以下の文章から経路案内のランドマークとして不敵なものを削除して、それ以外のものは何枚目から何枚目に写っているか出力して。"+set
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
            "content": [              {"type": "text", "text": setrem},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+setrem)
print("-------------------------------")
print("\n"+res.choices[0].message.content)





max="以下の文章から、7枚目に写っていて、かつ最も多くの枚数に写っているものをおしえて。(複数の場合は全て教えて)"+sumed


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





rem="以下の文章から、経路案内のランドマークとして不適なものだけを削除して。"+sumed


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
            "content": [              {"type": "text", "text": rem},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+rem)
print("-------------------------------")
print("\n"+res.choices[0].message.content)


rem2="以下の文章から、経路案内のランドマークとして不適なものだけを削除して。"+maxed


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
            "content": [              {"type": "text", "text": rem2},
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+rem2)
print("-------------------------------")
print("\n"+res.choices[0].message.content)






me="画像をもとに以下の"+sumed+"の各内容について色や形、大きさ、書かれている文字などについて具体的に詳しく説明して。その認識の信頼度についても教えて"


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
                {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image6}"}}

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







one="画像内で経路案内のランドマークとして使えそうなものを具体的に列挙して"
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
            "content": [              {"type": "text", "text": one},
                                      {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image6}"}}, 
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+one)
print("-------------------------------")
print("\n"+res.choices[0].message.content)


rec="画像内に写っているものについて列挙して、それぞれについて詳しく具体的に色や文字、それが一時的なものか常設的なものかなどを説明して"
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
            "content": [              {"type": "text", "text": rec},
                                      {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image6}"}}, 
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+rec)
print("-------------------------------")
print("\n"+res.choices[0].message.content)


kan="画像内に写っている看板ついて詳しく具体的に色や文字、それが一時的なものか常設的なものかなどを説明して"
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
            "content": [              {"type": "text", "text": kan},
                                      {"type": "image_url", "image_url":{"url": f"data:image/jpeg;base64,{base64_image6}"}}, 
                                 
                                
            ],
        },
],
)
print("-------------------------------")
print("\n"+kan)
print("-------------------------------")
print("\n"+res.choices[0].message.content)