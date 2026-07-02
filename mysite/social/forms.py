from django import forms
from django.contrib.auth.models import User
from .models import Post, Story, Profile, Comment, Collection,DiaryEntry


class SignupForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput,label="Password")
    password2 = forms.CharField(widget=forms.PasswordInput,label="Confirm Password")

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2']
        help_texts={
            'username':None
        }

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password'); p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['image', 'video', 'caption']

class StoryForm(forms.ModelForm):
    class Meta:
        model = Story
        fields = ['image', 'video', 'text']

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'avatar']

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']

class CollectionForm(forms.ModelForm):
    class Meta:
        model = Collection
        fields = ['title']


class DiaryEntryForm(forms.ModelForm):
    class Meta:
        model = DiaryEntry
        fields = ['title', 'content', 'attachment']
        widgets = {
            'content': forms.Textarea(attrs={'rows':5, 'placeholder':'Write your diary here...'}),
            'title': forms.TextInput(attrs={'placeholder':'Title'}),
        }
