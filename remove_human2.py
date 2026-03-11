#!/usr/bin/env python


from rembg import remove
from PIL import Image
import io
import cv2
import numpy



#            cd ./catkin_ws/src/ros_class_yoshizawa/src



#うまくいかない
input_path =  "../image/bag_image_2025-05-27_7315.jpg" # 入力画像のパス
output_path = "../image/bag_image_2025-05-27_7315mask.jpg" # 出力画像のパス
result_path = "../image/bag_image_2025-05-27_7315remove.jpg" # 出力画像のパス


#まぁまぁ
input_path =  "../image/bag_image_2025-05-29-1_80.jpg" # 入力画像のパス
output_path = "../image/bag_image_2025-05-29-1_80mask.jpg" # 出力画像のパス
result_path = "../image/bag_image_2025-05-29-1_80remove.jpg" # 出力画像のパス




# 画像を読み込む
with open(input_path, "rb") as inp_file:
    input_image = inp_file.read()

print(type(input_image))

# 背景を削除する
output_image = remove(input_image)






# 結果を保存する
output_image = Image.open(io.BytesIO(output_image))
#output_image = output_image.convert('RGB')



# 透過部分を白で埋める
background = Image.new('RGB', output_image.size, (255, 255, 255))
background.paste(output_image, (0, 0), output_image)


background = cv2.bitwise_not(numpy.array(background))


cv2.imwrite(output_path,cv2.cvtColor(background, cv2.COLOR_BGR2GRAY))

print(f"背景が削除された画像が保存されました: {output_path}")



num_byteio = io.BytesIO(input_image)
with Image.open(num_byteio) as img:
  num_numpy = numpy.asarray(img)


result = cv2.inpaint(num_numpy, cv2.cvtColor(background, cv2.COLOR_BGR2GRAY), 5, cv2.INPAINT_TELEA)

cv2.imwrite(result_path,result)

print(f"背景が削除された画像が保存されました: {result_path}")