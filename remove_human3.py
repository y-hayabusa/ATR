#!/usr/bin/env python

import cv2
from segment_anything import sam_model_registry, SamAutomaticMaskGenerator
import torch
import matplotlib.pyplot as plt
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import numpy

# モデルとチェックポイント
checkpoint_path = "sam_vit_h_4b8939.pth"
model_type = "vit_h"

clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")


# モデルのロード
device = "cuda" if torch.cuda.is_available() else "cpu"
sam = sam_model_registry[model_type](checkpoint=checkpoint_path)
sam.to(device)

# 自動マスク生成器の作成
mask_generator = SamAutomaticMaskGenerator(sam)

# 入力画像を読み込み (RGB)
image = cv2.imread("../image/bag_image_2025-05-27_7315.jpg")
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# マスクの生成
masks = mask_generator.generate(image)

labels = [
    "a person", "a man", "a woman", "a human", "a mannequin", "a statue",
    "a dog", "a backpack", "a chair", "a coat", "a shadow", "a wall"
]

newmask=[]

# マスク領域から画像を切り出す
for mask in masks:
    x, y, w, h = mask["bbox"]
    cropped = image[y:y+h, x:x+w]  # RGB画像を切り出し
    pil_image = Image.fromarray(cropped)


    inputs = clip_processor(text=labels, images=pil_image, return_tensors="pt", padding=True)
    outputs = clip_model(**inputs)
    logits_per_image = outputs.logits_per_image
    probs = logits_per_image.softmax(dim=1)[0]

    person_prob = probs[:4].sum().item()
    print(person_prob)
    if person_prob > 0.5:
        # これは人物と判定
        print("per")
        newmask.append(mask)

print(newmask)

#i=0
#for i in range(len(newmask)):

    # 最初のマスクを表示
#plt.imshow(newmask[0]["segmentation"])
#plt.axis('off')
#plt.show()
    #i=i+1


for i, mask in enumerate(newmask):
    mask_img = (mask["segmentation"].astype(numpy.uint8)) * 255
    cv2.imwrite(f"../image/bag_image_2025-05-27_7315mask_{i:03d}.png", mask_img)