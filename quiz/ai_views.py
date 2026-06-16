import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
from io import BytesIO
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.renderers import JSONRenderer, BrowsableAPIRenderer
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from django.http import HttpResponse
from .serializers import ImageRecognitionSerializer

# 加载模型（只加载一次）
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


class RecognizeImageAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    renderer_classes = [JSONRenderer, BrowsableAPIRenderer]

    def _wants_html(self, request):
        """判断请求是否来自浏览器（期望 HTML 响应）"""
        accept = request.META.get('HTTP_ACCEPT', '')
        return 'text/html' in accept or request.META.get('HTTP_USER_AGENT', '').startswith('Mozilla')

    def get(self, request, format=None):
        if self._wants_html(request):
            return HttpResponse(HTML_FORM, content_type='text/html; charset=utf-8')
        return Response({'message': '请使用 POST 方法上传图片'})

    def post(self, request, format=None):
        if not self._wants_html(request):
            # API 客户端：返回纯 JSON
            return self._do_recognize(request)

        # 浏览器：返回带结果的 HTML 页面
        serializer = ImageRecognitionSerializer(data=request.data)
        if not serializer.is_valid():
            return HttpResponse(
                HTML_FORM.replace('<!-- RESULT -->', '<p style="color:#c00">请先选择一张图片</p>'),
                content_type='text/html; charset=utf-8')

        image_file = serializer.validated_data['image']
        try:
            results = self._predict(image_file)
        except Exception as e:
            return HttpResponse(
                HTML_FORM.replace('<!-- RESULT -->', f'<p style="color:#c00">识别失败: {e}</p>'),
                content_type='text/html; charset=utf-8')

        rows = ''.join(
            f'<tr><td>{r["tag"]}</td><td>{r["probability"]}%</td></tr>'
            for r in results
        )
        result_html = f'''
        <div style="background:#e8f5e9;border:1px solid #4caf50;border-radius:6px;padding:16px;margin-top:12px">
            <h3 style="margin:0 0 12px;color:#2e7d32">识别结果</h3>
            <table style="width:100%;border-collapse:collapse">
                <tr style="background:#c8e6c9"><th style="padding:8px;text-align:left">类别</th><th style="padding:8px;text-align:left">置信度</th></tr>
                {rows}
            </table>
        </div>'''
        return HttpResponse(
            HTML_FORM.replace('<!-- RESULT -->', result_html),
            content_type='text/html; charset=utf-8')

    def _do_recognize(self, request):
        serializer = ImageRecognitionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'error': '请上传图片'}, status=status.HTTP_400_BAD_REQUEST)

        image_file = serializer.validated_data['image']
        try:
            results = self._predict(image_file)
        except Exception as e:
            return Response({'error': f'识别失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({'results': results})

    def _predict(self, image_file):
        image = Image.open(BytesIO(image_file.read())).convert('RGB')
        input_tensor = transform(image).unsqueeze(0)

        with torch.no_grad():
            output = model(input_tensor)

        probabilities = torch.nn.functional.softmax(output[0], dim=0)
        top3_prob, top3_catid = torch.topk(probabilities, 3)

        results = []
        for i in range(3):
            results.append({
                'tag': categories[top3_catid[i]],
                'probability': round(top3_prob[i].item() * 100, 2)
            })
        return results


HTML_FORM = '''<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>图片识别</title>
<style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 600px; margin: 40px auto; padding: 20px; }
    h1 { font-size: 22px; }
    form { background: #f5f5f5; padding: 20px; border-radius: 8px; }
    input[type="file"] { margin: 10px 0; }
    button { background: #1976d2; color: #fff; border: none; padding: 10px 24px; border-radius: 4px; font-size: 15px; cursor: pointer; }
    button:hover { background: #1565c0; }
</style>
</head>
<body>
<h1>图片识别</h1>
<p>上传一张图片，AI 会识别其中的物体（基于 ResNet-50）</p>
<form method="POST" enctype="multipart/form-data">
    <input type="file" name="image" accept="image/*" required>
    <br>
    <button type="submit">上传并识别</button>
</form>
<!-- RESULT -->
</body>
</html>'''
