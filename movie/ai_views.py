# movie/ai_views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import IntroductionRecognitionSerializer
from transformers import pipeline

# 加载模型
classifier = pipeline("zero-shot-classification",
                       model="MoritzLaurer/mDeBERTa-v3-base-mnli-xnli")

class PredictCategoryAPIView(APIView):
    serializer_class = IntroductionRecognitionSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        if not serializer.is_valid():
            return Response({'error': '请输入剧情简介'}, status=400)

        text = serializer.validated_data['introduction']
        results = self._predict(text)
        return Response({'results': results})

    def _predict(self, text):
        result = classifier(text, candidate_labels=["动作", "科幻", "喜剧", "恐怖", "爱情", "悬疑", "动画", "纪录片"])
        results=[]
        for i in range(3):
            results.append({
                     'category':result['labels'][i],
                     'probability':round(result['scores'][i]*100,1)
            })
        return results