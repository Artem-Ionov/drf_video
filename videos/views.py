from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Count, F, OuterRef, Q, Subquery
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Like, Video
from .serializers import VideoSerializer


class VideoList(APIView):

    def get(self, request):

        if request.user.is_staff:
            videos = Video.objects.all()
        elif request.user.is_authenticated:
            videos = Video.objects.filter(Q(is_published=True) | Q(owner=request.user))
        else:
            videos = Video.objects.filter(is_published=True)

        paginator = Paginator(videos, 10)
        page_number = request.GET.get("page")
        page_obj = paginator.get_page(page_number)

        serializer = VideoSerializer(page_obj, many=True)

        return Response(
            {
                "count": paginator.count,
                "next": page_obj.next_page_number() if page_obj.has_next() else None,
                "previous": (
                    page_obj.previous_page_number() if page_obj.has_previous() else None
                ),
                "data": serializer.data,
            }
        )


class VideoDetail(APIView):

    def get(self, request, pk):
        video = get_object_or_404(Video, pk=pk)

        if (
            not video.is_published
            and video.owner != request.user
            and not request.user.is_staff
        ):
            return Response({"error": "forbidden"}, status=status.HTTP_403_FORBIDDEN)

        serializer = VideoSerializer(video)
        return Response(serializer.data)


class VideoLike(APIView):

    def post(self, request, pk):
        video = get_object_or_404(Video, pk=pk)
        _, created = Like.objects.get_or_create(video=video, user=request.user)
        if (created):  
            Video.objects.filter(pk=pk).update(total_likes=F("total_likes") + 1)
            return Response({"status": "liked"})
        return Response({"status": "already_liked"})

    def delete(self, request, pk):
        video = get_object_or_404(Video, pk=pk)  
        deleted, _ = Like.objects.filter(video=video, user=request.user).delete()
        if deleted:
            Video.objects.filter(pk=pk).update(total_likes=F("total_likes") - 1)
            return Response({"status": "unliked"})
        return Response({"status": "not_liked"})


class VideoIds(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):
        video_ids = Video.objects.filter(is_published=True).values_list("id", flat=True)
        return Response({"ids": list(video_ids)})


class StatisticsGroupBy(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):
        users = User.objects.annotate(likes_count=Count("like"))
        data = [
            {
                "user_id": user.id,
                "username": user.username,
                "likes_count": user.likes_count,
            }
            for user in users
        ]
        return Response(data)


class StatisticsSubquery(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):
        likes_subquery = (
            Like.objects.filter(user_id=OuterRef("id"))
            .values("user")
            .annotate(count=Count("id"))
            .values("count")
        )
        users = User.objects.annotate(likes_count=Subquery(likes_subquery))
        data = [
            {
                "user_id": user.id,
                "username": user.username,
                "likes_count": user.likes_count,
            }
            for user in users
        ]
        return Response(data)
