from django.db import models

class Question(models.Model):
      title=models.CharField('标题',max_length=200)
      answer=models.TextField('答案')
   
      class Meta:
               verbose_name='题目'
               verbose_name_plural=verbose_name

      def __str__(self):
               return self.title