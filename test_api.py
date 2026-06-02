import requests

url = "http://127.0.0.1:8000/api/recognize/"

# 用一张网上图片测试
image_url = "https://raw.githubusercontent.com/pytorch/hub/master/images/dog.jpg"
image_data = requests.get(image_url).content

files = {'image': ('dog.jpg', image_data, 'image/jpeg')}
response = requests.post(url, files=files)

print(response.json())