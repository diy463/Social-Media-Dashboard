from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.utils import timezone
from django.db.models import Count
from datetime import timedelta
from django.db.models import Q
from .models import Post, Like, Follow, SavedItem, Story, Notification, Collection, Comment,Profile,Message,ChatRoom,DiaryEntry
from .forms import SignupForm, PostForm, StoryForm, ProfileForm, CommentForm, CollectionForm,DiaryEntryForm

def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password']
            )
            login(request, user)
            return redirect('feed')
    else:
        form = SignupForm()
    return render(request, 'social/signup.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('feed')
    else:
        form = AuthenticationForm()
    return render(request, 'social/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')




@login_required
def feed_view(request):
    # 🔹 Users to show posts from
    following_ids = Follow.objects.filter(
        follower=request.user
    ).values_list('following_id', flat=True)

    user_ids = list(following_ids) + [request.user.id]

    # 🔍 Search query
    search_query = request.GET.get('q', '').strip()

    # 📌 Base posts queryset
    posts = Post.objects.filter(owner_id__in=user_ids)

    # 🔍 Apply search if exists
    if search_query:
        posts = posts.filter(
            Q(caption__icontains=search_query) |
            Q(owner__username__icontains=search_query)
        )

    posts = posts.order_by('-created')

    # 📄 Pagination
    paginator = Paginator(posts, 6)
    posts_page = paginator.get_page(request.GET.get('page'))

    # 👥 Suggestions
    suggestions = User.objects.exclude(id__in=user_ids)\
        .annotate(fcount=Count('followers_set'))\
        .order_by('-fcount')[:6]
    followers = Follow.objects.filter(following=request.user).select_related('follower')

    # 🔔 Notifications
    unread_count = Notification.objects.filter(
        recipient=request.user,
        read=False
    ).count()

    # 📸 Stories
    stories = Story.objects.filter(
        owner_id__in=user_ids,
        expires_at__gt=timezone.now()
    ).order_by('-created')

    return render(request, 'social/feed.html', {
        'posts': posts_page,
        'suggestions': suggestions,
        'unread_count': unread_count,
        'stories': stories,
        'search_query': search_query,  # optional
    })


@login_required
def post_create_view(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            return redirect('feed')
    else:
        form = PostForm()
    return render(request, 'social/upload_post.html', {'form': form})


@login_required
def post_detail_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comment_form = CommentForm()

    if request.method == 'POST' and request.user.is_authenticated:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            c = comment_form.save(commit=False)
            c.user = request.user
            c.post = post
            c.save()

            # Create notification if not self-comment
            if post.owner != request.user:
                Notification.objects.create(
                    actor=request.user,
                    recipient=post.owner,
                    post=post,
                    notif_type='comment',
                    message=f"{request.user.username} commented: {c.text[:100]}"
                )

    return render(request, 'social/post_detail.html', {
        'post': post,
        'comment_form': comment_form,
        'comments': post.comments.all()
    })



@login_required
def toggle_like(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like = Like.objects.filter(user=request.user, post=post)

    if like.exists():
        # Unlike
        like.delete()

        # Delete notification if exists
        Notification.objects.filter(
            actor=request.user,
            recipient=post.owner,
            post=post,
            notif_type='like'
        ).delete()
    else:
        # Like
        Like.objects.create(user=request.user, post=post)

        # Create notification only if not self-like
        if post.owner != request.user:
            Notification.objects.create(
                actor=request.user,
                recipient=post.owner,
                post=post,
                notif_type='like',
                message=f"{request.user.username} liked your post"
            )

    return redirect(request.META.get('HTTP_REFERER', 'feed'))



@login_required
def toggle_follow(request, username):
    to_user = get_object_or_404(User, username=username)

    if to_user == request.user:
        return redirect('profile', username=username)

    follow = Follow.objects.filter(follower=request.user, following=to_user)

    if follow.exists():
        # Unfollow
        follow.delete()

        # Delete notification if exists
        Notification.objects.filter(
            actor=request.user,
            recipient=to_user,
            notif_type='follow'
        ).delete()
    else:
        # Follow
        Follow.objects.create(follower=request.user, following=to_user)

        # Create notification
        Notification.objects.create(
            actor=request.user,
            recipient=to_user,
            notif_type='follow',
            message=f"{request.user.username} started following you"
        )

    return redirect('profile', username=username)





@login_required
def toggle_save(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        s = SavedItem.objects.filter(user=request.user, post=post)
        if s.exists():
            s.delete()
        else:
            SavedItem.objects.create(user=request.user, post=post)
    return redirect(request.META.get('HTTP_REFERER', 'feed'))



@login_required
def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)

    # ✅ Ensure profile exists (VERY IMPORTANT for bio & avatar)
    Profile.objects.get_or_create(user=profile_user)

    # POSTS
    posts = Post.objects.filter(owner=profile_user).order_by('-created')

    # STORIES (only active stories)
    stories = Story.objects.filter(
        owner=profile_user,
        expires_at__gt=timezone.now()
    ).order_by('-created')

    # FOLLOW STATUS
    is_following = False
    if request.user != profile_user:
        is_following = Follow.objects.filter(
            follower=request.user,
            following=profile_user
        ).exists()

    # COUNTS
    followers_count = Follow.objects.filter(following=profile_user).count()
    following_count = Follow.objects.filter(follower=profile_user).count()
    story_count = stories.count()

    return render(request, 'social/user_profile.html', {
        'profile_user': profile_user,
        'posts': posts,
        'stories': stories,              
        'is_following': is_following,
        'followers_count': followers_count,
        'following_count': following_count,
    })






def search_view(request):
    q = request.GET.get('q', '').strip()
    results = []

    if q:
        results = User.objects.filter(username__icontains=q)

    return render(request, 'social/search.html', {
        'results': results,
        'q': q
    })






@login_required
def story_upload_view(request):
    if request.method == 'POST':
        form = StoryForm(request.POST, request.FILES)
        if form.is_valid():
            story = form.save(commit=False)
            story.owner = request.user
            story.expires_at = timezone.now() + timedelta(hours=24)  # your expiry
            story.save()
            print("Story saved:", story)  # Debug
            return redirect('feed')
    else:
        form = StoryForm()
    return render(request, 'social/story_upload.html', {'form': form})



def active_stories_view(request):
    stories = Story.objects.filter(expires_at__gt=timezone.now()).order_by('-created')
    return render(request, 'social/story_view.html', {'stories': stories})


@login_required
def notifications_view(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    )

    # mark as read
    notifications.filter(read=False).update(read=True)

    return render(request, 'social/notifications.html', {
        'notifications': notifications
    })


@login_required
def mark_notification_read(request, notif_id):
    if request.method == 'POST':
        n = get_object_or_404(Notification, id=notif_id, recipient=request.user)
        n.read = True
        n.save()
    return redirect('notifications')



@login_required
def edit_profile(request):
    profile = request.user.profile

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'social/edit_profile.html', {'form': form})



@login_required
def saved_posts_view(request):
    items = SavedItem.objects.filter(user=request.user).select_related('post')
    return render(request, 'social/saved_posts.html', {'items': items})


@login_required
def collections_view(request):
    collections = request.user.collections.all()
    if request.method == 'POST':
        form = CollectionForm(request.POST)
        if form.is_valid():
            col = form.save(commit=False)
            col.user = request.user
            col.save()
            return redirect('collections')
    else:
        form = CollectionForm()
    return render(request, 'social/collections.html', {'collections': collections, 'form': form})


@login_required
def collection_detail_view(request, collection_id):
    col = get_object_or_404(Collection, id=collection_id, user=request.user)
    return render(request, 'social/collection_detail.html', {'collection': col})
@login_required
def save_to_collection(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == 'POST':
        collection_id = request.POST.get('collection_id')
        collection = get_object_or_404(Collection, id=collection_id, user=request.user)
        collection.posts.add(post)
        collection.save()
        return redirect(request.META.get('HTTP_REFERER', 'home'))

@login_required
def delete_post_view(request, post_id):
    post = get_object_or_404(Post, id=post_id, owner=request.user)
    if request.method == 'POST':
        post.delete()
        return redirect('profile', username=request.user.username)
    return render(request, 'social/confirm_delete.html', {'object': post, 'type': 'post'})


@login_required
def delete_story(request, story_id):
    story = get_object_or_404(Story, id=story_id, owner=request.user)

    if request.method == "POST":
        story.delete()
        return redirect('profile', username=request.user.username)

    return render(request, 'social/confirm_delete.html', {
        'story': story
    })

@login_required
def story_detail(request, story_id):
    story = get_object_or_404(Story, id=story_id)
    return render(request, 'social/story_detail.html', {'story': story})




@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    # Only allow the comment owner to delete
    if comment.user == request.user:
        comment.delete()
    return redirect('post_detail', post_id=comment.post.pk)


@login_required
def suggestions_view(request):
    # users I follow
    following_ids = Follow.objects.filter(
        follower=request.user
    ).values_list('following_id', flat=True)

    # suggested users
    suggestions = User.objects.exclude(
        id__in=following_ids
    ).exclude(
        id=request.user.id
    )

    return render(request, 'social/suggestions.html', {
        'suggestions': suggestions
    })
@login_required
def followers_list(request, username):
    user = get_object_or_404(User, username=username)

    followers = Follow.objects.filter(
        following=user
    ).select_related('follower')

    return render(request, 'social/followers_list.html', {
        'profile_user': user,
        'followers': followers
    })
@login_required
def following_list(request, username):
    user = get_object_or_404(User, username=username)

    following = Follow.objects.filter(
        follower=user
    ).select_related('following')

    return render(request, 'social/following_list.html', {
        'profile_user': user,
        'following': following
    })


@login_required
def chat_list(request):
    rooms = request.user.chatrooms.all()
    return render(request, 'social/chat_list.html', {'rooms': rooms})





@login_required
def chat_room(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id)

    # Security: allow only participants
    if request.user not in room.participants.all():
        return redirect('chat_list')

    # Get the other user (not the logged-in user)
    other_user = room.participants.exclude(id=request.user.id).first()

    if request.method == 'POST':
        content = request.POST.get('message')
        if content:
            Message.objects.create(
                room=room,
                sender=request.user,
                content=content
            )
        return redirect('chat_room', room_id=room.id)

    messages = room.messages.order_by('timestamp')

    return render(request, 'social/chat_room.html', {
        'room': room,
        'messages': messages,
        'other_user': other_user,
    })

def start_chat(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    room = ChatRoom.objects.filter(participants=request.user).filter(participants=other_user).first()
    if not room:
        room = ChatRoom.objects.create()
        room.participants.add(request.user, other_user)
    return redirect('chat_room', room_id=room.id)



@login_required
def follow_user(request, user_id):
    if request.method == "POST":
        user_to_follow = get_object_or_404(User, id=user_id)

        if user_to_follow != request.user:
            Follow.objects.get_or_create(
                follower=request.user,
                following=user_to_follow
            )

    return redirect('feed')


from django.contrib import messages as django_messages  # to show feedback

@login_required
def delete_message(request, room_id, message_id):
    room = get_object_or_404(ChatRoom, id=room_id)
    message_obj = get_object_or_404(Message, id=message_id)

    # Only sender can delete their message
    if request.user == message_obj.sender:
        message_obj.delete()
        django_messages.success(request, "Message deleted successfully.")
    else:
        django_messages.error(request, "You cannot delete this message.")

    return redirect('chat_room', room_id=room_id)


@login_required
def clear_chat(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id)

    # Only participants can clear the chat
    if request.user in room.participants.all():
        room.messages.all().delete()
        django_messages.success(request, "Chat cleared successfully.")
    else:
        django_messages.error(request, "You cannot clear this chat.")

    return redirect('chat_room', room_id=room_id)

@login_required
def diary_list(request):
    entries = DiaryEntry.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'social/diary_list.html', {'entries': entries})

@login_required
def diary_create(request):
    if request.method == 'POST':
        form = DiaryEntryForm(request.POST, request.FILES)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.user = request.user
            entry.save()
            return redirect('diary_list')
    else:
        form = DiaryEntryForm()
    return render(request, 'social/diary_form.html', {'form': form})

@login_required
def diary_detail(request, entry_id):
    entry = get_object_or_404(DiaryEntry, id=entry_id, user=request.user)
    return render(request, 'social/diary_detail.html', {'entry': entry})

from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from .models import DiaryEntry

@login_required
def diary_delete(request, entry_id):
    entry = get_object_or_404(
        DiaryEntry,
        id=entry_id,
        user=request.user
    )

    if request.method == "POST":
        entry.delete()
        return redirect('diary_list')

    return render(request, 'social/diary_confirm_delete.html', {
        'entry': entry
    })


