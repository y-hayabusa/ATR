#!/usr/bin/env python

import openai
import os
import requests

from rembg import remove
from PIL import Image
import base64

#初期設定


#入力ファイルパス
input_image_path = "../image/bag_image_2025-05-27_900.jpg"
person_removed_image_path =  "../image/bag_image_2025-05-27_1011remove.jpg"
mask_image_path ="../image/bag_image_2025-05-27_1011mask.jpg"

#人物マスク作成 (rembg)
with open(input_image_path, "rb") as f:
    input_image = f.read()

# rembg で人物だけ透明化した画像を取得
output_image = remove(input_image)

# 保存
with open(mask_image_path, "wb") as f:
    f.write(output_image)

#マスク画像作成 (白黒マスク)
# rembg 出力は alpha channel → 白黒マスク化
mask_img = Image.open(mask_image_path).convert("RGBA")
mask_data = mask_img.getdata()

new_data = []
for item in mask_data:
    # alpha > 0 → 白、alpha == 0 → 黒
    if item[3] > 0:
        new_data.append((255, 255, 255, 255))
    else:
        new_data.append((0, 0, 0, 255))

mask_img.putdata(new_data)
mask_img = mask_img.convert("RGB")  # OpenAI API 用に RGB に変換
mask_img.save(mask_image_path)

print(f"人物マスク作成完了: {mask_image_path}")

#DALL·E API で人物消去
response = openai.Image.create_edit(
    image=open(input_image_path, "rb"),
    mask=open(mask_image_path, "rb"),
    prompt="Remove all people from the image and fill the background naturally",
    n=1,
    size="1024x1024",
    response_format="url",
)

edited_image_url = response["data"][0]["url"]
print(f"人物除去後画像URL: {edited_image_url}")

#画像をダウンロードして保存
image_data = requests.get(edited_image_url).content
with open(person_removed_image_path, "wb") as f:
    f.write(image_data)

print(f"人物除去後画像保存完了: {person_removed_image_path}")

#GPT-4o Vision で画像認識
# 画像をBase64化
with open(person_removed_image_path, "rb") as image_file:
    image_bytes = image_file.read()
    encoded_image = base64.b64encode(image_bytes).decode()

# Vision API 呼び出し
vision_response = openai.ChatCompletion.create(
    model="gpt-4o",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Describe the contents of this image in detail. What objects and scene are present?"},
                {"type": "image_url", "image_url": f"data:image/png;base64,{encoded_image}"}
            ]
        }
    ],
    max_tokens=1024
)

# 結果表示
description = vision_response['choices'][0]['message']['content']
print("\n--- 画像認識結果 ---")
print(description)
