from django.db import models

class Book(models.Model):
         title=models.CharField('书名',max_length=100)
         author=models.CharField('作者',max_length=50)
 
         class Meta: 
                verbose_name='图书'
                verbose_name_plural=verbose_name