
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    path('datasets/', views.dataset_list, name='dataset_list'),

    path('datasets/create/', views.create_dataset, name='create_dataset'),

    path(
        'datasets/delete/<int:dataset_id>/',
        views.delete_dataset,
        name='delete_dataset'
    ),

    path(
        'datasets/<int:dataset_id>/upload/',
        views.upload_images,
        name='upload_images'
    ),

    path(
        'datasets/<int:dataset_id>/gallery/',
        views.image_gallery,
        name='image_gallery'
    ),

    path(
        'images/<int:image_id>/annotate/',
        views.add_annotation,
        name='add_annotation'
    ),

    path(
        'annotation/<int:annotation_id>/edit/',
        views.edit_annotation,
        name='edit_annotation'
    ),

    path(
        'annotation/<int:annotation_id>/delete/',
        views.delete_annotation,
        name='delete_annotation'
    ),

    path(
        'datasets/<int:dataset_id>/export/csv/',
        views.export_csv,
        name='export_csv'
    ),

    path(
        'datasets/<int:dataset_id>/export/json/',
        views.export_json,
        name='export_json'
    ),
    path(
    'annotations/',
    views.annotations_dashboard,
    name='annotations_dashboard'
),
path(
    'datasets/<int:dataset_id>/bulk-annotate/',
    views.bulk_annotate,
    name='bulk_annotate'
),
path(
    'images/<int:image_id>/delete/',
    views.delete_image,
    name='delete_image'
),
    path(
        'datasets/<int:dataset_id>/ai-auto-annotate/',
        views.ai_auto_annotate,
        name='ai_auto_annotate'
    ),
    path(
        'datasets/<int:dataset_id>/ai-auto-annotate/',
        views.ai_auto_annotate,
        name='ai_auto_annotate'
    ),
        path(
        'datasets/<int:dataset_id>/bulk-delete/',
        views.bulk_delete_images,
        name='bulk_delete_images'
    ),
        path(
        'datasets/<int:dataset_id>/ai-suggestions/',
        views.ai_suggestions,
        name='ai_suggestions'
    ),
]



