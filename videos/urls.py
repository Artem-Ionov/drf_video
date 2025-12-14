from django.urls import path

from .views import VideoList, VideoDetail, VideoLike, VideoIds, StatisticsGroupBy, StatisticsSubquery


urlpatterns = [
    path("api/", VideoList.as_view(), name="api_video_list"),
    path("api/<int:pk>", VideoDetail.as_view(), name="api_video_detail"),
    path("api/<int:pk>/likes/", VideoLike.as_view(), name="api_video_like"),
    path("api/ids/", VideoIds.as_view(), name="api_video_id"),
    path("api/statistics-group-by/", StatisticsGroupBy.as_view(), name="api_statistics_groupby"),
    path("api/statistics-subquery/", StatisticsSubquery.as_view(), name="api_statistics_subquery"),
]