import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
import requests
from io import BytesIO

# 1. 加载预训练模型（已经训练好的 ResNet50）
print("正在加载模型...")
model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
model.eval()
print("模型加载完成！")

# 2. 准备图片处理规则
transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

# 3. 下载一张测试图片（一只猫）
url = "https://raw.githubusercontent.com/pytorch/hub/master/images/dog.jpg"
print(f"正在下载图片: {url}")
response = requests.get(url)
image = Image.open(BytesIO(response.content))

# 4. 处理图片并识别
input_tensor = transform(image).unsqueeze(0)

with torch.no_grad():
    output = model(input_tensor)

# 5. 获取分类结果
with open("imagenet_classes.txt") as f:
    categories = [s.strip() for s in f.readlines()]

probabilities = torch.nn.functional.softmax(output[0], dim=0)
top5_prob, top5_catid = torch.topk(probabilities, 5)

print("\n识别结果（Top 5）：")
for i in range(5):
    print(f"  {categories[top5_catid[i]]}: {top5_prob[i].item()*100:.2f}%")