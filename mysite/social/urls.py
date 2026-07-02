from django.urls import path
from . import views

urlpatterns = [
path('', views.feed_view, name='feed'),

path('signup/', views.signup_view, name='signup'),  
path('login/', views.login_view, name='login'),  
path('logout/', views.logout_view, name='logout'),  

path('post/new/', views.post_create_view, name='post_create'),  
path('post/<int:post_id>/', views.post_detail_view, name='post_detail'),  
path('post/<int:post_id>/like/', views.toggle_like, name='toggle_like'),  
path('post/<int:post_id>/save/', views.toggle_save, name='toggle_save'),  
path('post/<int:post_id>/delete/', views.delete_post_view, name='delete_post'),
  path('comment/<int:pk>/delete/', views.delete_comment, name='delete_comment'),


path('profile/edit/', views.edit_profile, name='edit_profile'),
path('profile/<str:username>/', views.profile_view, name='profile'),  
path('profile/<str:username>/follow/', views.toggle_follow, name='toggle_follow'),  


path('search/', views.search_view, name='search'),  

path('stories/upload/', views.story_upload_view, name='story_upload'),  
path('stories/', views.active_stories_view, name='stories'),  
path('story/<int:story_id>/', views.story_detail, name='story_detail'),
path('story/<int:story_id>/delete/', views.delete_story, name='delete_story'),



path('notifications/', views.notifications_view, name='notifications'),  
path('notifications/<int:notif_id>/read/', views.mark_notification_read, name='read_notification'),  

path('saved/', views.saved_posts_view, name='saved_posts'),  
path('collections/', views.collections_view, name='collections'),  
path('collections/<int:collection_id>/', views.collection_detail_view, name='collection_detail'),
path('save-to-collection/<int:post_id>/', views.save_to_collection, name='save_to_collection'),

path('suggestions/', views.suggestions_view, name='suggestions'),
path('followers/<str:username>/', views.followers_list, name='followers_list'),
path('following/<str:username>/', views.following_list, name='following_list'),
path('start-chat/<int:user_id>/', views.start_chat, name='start_chat'),
path('chat/<int:room_id>/', views.chat_room, name='chat_room'),
path('chat/<int:room_id>/delete/<int:message_id>/', views.delete_message, name='delete_message'),
path('chat/<int:room_id>/clear/', views.clear_chat, name='clear_chat'),
path('chats/', views.chat_list, name='chat_list'),
path('follow/<int:user_id>/', views.follow_user, name='follow_user'),
path('diary/', views.diary_list, name='diary_list'),
path('diary/add/', views.diary_create, name='diary_create'),
path('diary/<int:entry_id>/', views.diary_detail, name='diary_detail'),
path('diary/<int:entry_id>/delete/', views.diary_delete, name='diary_delete'),








]

