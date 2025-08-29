from django.urls import path
from newspaper import views
from .views import SearchResultsView

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("about/", views.AboutView.as_view(), name="about"),
    path("post-list/", views.PostListView.as_view(), name="post-list"),
    path("post-detail/<int:pk>/", views.PostDetailView.as_view(), name="post-detail"),
    path(
    "post-by-category/<int:category_id>/",
    views.PostByCategoryView.as_view(),
    name="post-by-category",
),
    path("post-by-tag/<int:tag_id>/", views.PostByTagView.as_view(), name="post-by-tag"),
    path("tags/", views.TagListView.as_view(), name="tags"),
    path('categories/',views.CategoryListView.as_view(), name='categories'),
    path("contact/", views.ContactCreateView.as_view(), name="contact"),
    path("post-detail/<int:pk>/comment", views.CommentView.as_view(), name="add-comment"),
    path("newsletter/", views.NewsletterView.as_view(), name="newsletter"),
     path('search/', SearchResultsView.as_view(), name='search-results'),




]