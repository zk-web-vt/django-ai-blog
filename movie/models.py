from django.db import models

class Movie(models.Model):
         title=models.CharField('电影名',max_length=100)
         director=models.CharField('导演',max_length=50)
         year=models.IntegerField('上映年份')
         category=models.CharField('类型',max_length=100)
         score=models.DecimalField('评分',max_digits=3,decimal_places=1)
         introduction=models.TextField('剧情简介')

         class Meta:
                verbose_name='电影'
                verbose_name_plural=verbose_name

         def __str__(self):
                return self.title
