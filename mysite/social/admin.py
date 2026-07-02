

# Register your models here.
from django.contrib import admin
from .models import Profile, Post, Follow, Story, Notification, SavedItem, Collection, Comment

admin.site.register(Profile)
admin.site.register(Post)
admin.site.register(Follow)
admin.site.register(Story)
admin.site.register(Notification)
admin.site.register(SavedItem)
admin.site.register(Collection)
admin.site.register(Comment)
