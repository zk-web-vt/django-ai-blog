import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
from io import BytesIO
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from .models import Post, Category, Tag
from django.contrib.auth.models import User
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

# 加载模型（只加载一次，全局复用）
print("正在加载 AI 模型...")
model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
model.eval()

transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

# 加载分类标签
with open("imagenet_classes.txt") as f:
    categories = [s.strip() for s in f.readlines()]
print("模型加载完成！")


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
@csrf_exempt
def recognize_image(request):
    print("收到请求:", request.FILES)
    image_file = request.FILES.get('image')
    if not image_file:
        return Response({'error': '请上传图片'}, status=400)

    # 读取图片
    image = Image.open(BytesIO(image_file.read())).convert('RGB')

    # 识别
    input_tensor = transform(image).unsqueeze(0)
    with torch.no_grad():
        output = model(input_tensor)

    # 取 Top 5
    probabilities = torch.nn.functional.softmax(output[0], dim=0)
    top5_prob, top5_catid = torch.topk(probabilities, 5)

    results = []
    for i in range(5):
        results.append({
            'tag': categories[top5_catid[i]],
            'probability': round(top5_prob[i].item() * 100, 2)
        })

    return Response({'results': results})

@api_view(['POST'])
@parser_classes([JSONParser])
def create_post_with_tags(request):
    title = request.data.get('title', '未命名文章')
    body = request.data.get('body', '')
    tags = request.data.get('tags', '')  # 逗号分隔的标签名

    # 使用第一个分类（或创建一个默认分类）
    category, _ = Category.objects.get_or_create(name='AI生成')

    # 使用第一个用户作为作者
    user = User.objects.first()

    post = Post.objects.create(
        title=title,
        body=body,
        excerpt=body[:100] if body else '',
        category=category,
        author=user
    )

    # 处理标签
    tag_names = [t.strip() for t in tags.split(',') if t.strip()]
    for name in tag_names:
        tag, _ = Tag.objects.get_or_create(name=name)
        post.tags.add(tag)

    return Response({
        'id': post.id,
        'title': post.title,
        'message': '文章创建成功！'
    })