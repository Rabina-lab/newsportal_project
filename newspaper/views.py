from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, TemplateView, DetailView, CreateView
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.utils import timezone
from datetime import timedelta
from django.views.generic.edit import FormMixin
from django.http import JsonResponse
from django.db.models import Q

from newspaper.forms import ContactForm, CommentForm, NewsletterForm
from newspaper.models import Contact, OurTeam, Post, Advertisement, Tag, Category


class SidebarMixin:
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["popular_posts"] = Post.objects.filter(
            published_at__isnull=False, status="active"
        ).order_by("-published_at")[:5]

        context["advertisement"] = Advertisement.objects.all().order_by("-created_at").first()
        return context


class HomeView(SidebarMixin, ListView):
    model = Post
    template_name = "newsportal/home.html"
    context_object_name = "posts"
    queryset = Post.objects.filter(
        published_at__isnull=False, status="active"
    ).order_by("-published_at")[:4]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["featured_post"] = Post.objects.filter(
            published_at__isnull=False, status="active"
        ).order_by("-published_at", "-views_count").first()

        one_week_ago = timezone.now() - timedelta(days=7)
        context["weekly_top_posts"] = Post.objects.filter(
            published_at__isnull=False, status="active", published_at__gte=one_week_ago
        ).order_by("-published_at", "-views_count")[:5]

        context["breaking_news"] = Post.objects.filter(
            published_at__isnull=False, status="active", is_breaking_news=True
        ).order_by("-published_at")[:3]

        return context


class AboutView(TemplateView):
    template_name = "newsportal/about.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["our_teams"] = OurTeam.objects.all()
        return context


class PostListView(SidebarMixin, ListView):
    model = Post
    template_name = "newsportal/list/list.html"
    context_object_name = "posts"
    paginate_by = 1

    def get_queryset(self):
        return Post.objects.filter(
            published_at__isnull=False, status="active"
        ).order_by("-published_at")


class PostDetailView(SidebarMixin,FormMixin, DetailView):
    model = Post
    template_name = "newsportal/detail/detail.html"
    context_object_name = "post"
    form_class = CommentForm

    def get_queryset(self):
        query = super().get_queryset()
        return query.filter(published_at__isnull=False, status="active")
        return query

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        current_post = self.object
        current_post.views_count += 1
        current_post.save()
        
        context["related_posts"] = Post.objects.filter(
            published_at__isnull=False,
            status="active",
            category=self.object.category,
        ).exclude(id=self.object.id).order_by("-published_at", "-views_count")[:2]
        return context


class PostByCategoryView(SidebarMixin, ListView):
    model = Post
    template_name = "newsportal/list/list.html"
    context_object_name = "posts"
    paginate_by = 1

    def get_queryset(self):
        return Post.objects.filter(
            published_at__isnull=False,
            status="active",
            category__id=self.kwargs["category_id"],
        ).order_by("-published_at")


class PostByTagView(SidebarMixin, ListView):
    model = Post
    template_name = "newsportal/list/list.html"
    context_object_name = "posts"
    paginate_by = 1

    def get_queryset(self):
        return Post.objects.filter(
            published_at__isnull=False,
            status="active",
            tags__id=self.kwargs["tag_id"],  
        ).order_by("-published_at")


class TagListView(ListView):
    model = Tag
    template_name = "newsportal/tags.html"
    context_object_name = "tags"


class CategoryListView(ListView):
    model = Category
    template_name = "newsportal/categories.html"
    context_object_name = "categories"


class ContactCreateView(SuccessMessageMixin, CreateView):
    model = Contact
    template_name = "newsportal/contact.html"
    form_class = ContactForm
    success_url = reverse_lazy("contact")
    success_message = "Your message has been sent successfully!"

    def form_invalid(self, form):
        messages.error(
            self.request,
            "There was an error sending your message. Please check the form.",
        )
        return super().form_invalid(form)


class CommentView(LoginRequiredMixin, View):
    def get_context_data(self, post, form=None):
        context = {
            "post": post,
            "form": form if form else CommentForm(),
            "popular_posts": Post.objects.filter(
                published_at__isnull=False, status="active"
            ).order_by("-published_at")[:5],
            "related_posts": Post.objects.filter(
                published_at__isnull=False,
                status="active",
                category=post.category,
            ).exclude(id=post.id).order_by("-published_at", "-views_count")[:2]
        }
        return context

    def get(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        context = self.get_context_data(post)
        return render(request, "newsportal/detail/detail.html", context)

    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.post = post
            comment.save()
            messages.success(request, "Your comment has been posted.")
            return redirect("post-detail", pk=pk)
        else:
            context = self.get_context_data(post, form=form)
            return render(request, "newsportal/detail/detail.html", context)

class NewsletterView(View):
    def post(self, request):
        is_ajax = request.headers.get("x-requested-with") 
        if is_ajax == "XMLHttpRequest":
            form = NewsletterForm(request.POST)
            if form.is_valid():
                form.save()
                return JsonResponse(
                    {
                        "success": True,
                        "message": "SuccessFully subscribed to the newsletter.",
                    },
                    status=201,
                )
            else:
                return JsonResponse(
                    {
                        "success": False,
                        "message": "Cannot subscribe to the newsletter.",
                    },
                    status=400,
                )
        else:
            return JsonResponse(
                {
                    "success": False,
                    "message": "Cannot process. Must be an AJAX XMLHttpRequest",
                },
                status=400,
            )




class SearchResultsView(ListView):
    model = Post
    template_name = 'newsportal/search_results.html'
    context_object_name = 'results'
    paginate_by = 3  

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        return Post.objects.filter(
            Q(title__icontains=query) | Q(content__icontains=query),
            published_at__isnull=False,
            status='active'
        ).order_by('-published_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        # Pagination range logic
        paginator = context['paginator']
        page_obj = context['page_obj']
        current_page = page_obj.number
        total_pages = paginator.num_pages 

        # Show 1 pages at a time
        page_range = 1
        start_index = max(current_page - (page_range // 2), 1)
        end_index = min(start_index + page_range - 1, total_pages)

        start_index = max(end_index - page_range + 1, 1)

        context['custom_page_range'] = range(start_index, end_index + 1)

        return context
