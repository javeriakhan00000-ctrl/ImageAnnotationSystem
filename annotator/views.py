
import csv
import json
from django.db import transaction
from pathlib import PurePosixPath

from PIL import Image as PILImage

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.core.files.base import ContentFile

from .models import Dataset, Image, Annotation
from django.core.paginator import Paginator
from django.urls import reverse
from django.utils import timezone
from .ai_detector import detect_objects
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
MAX_IMAGE_SIZE = 50 * 1024 * 1024

def dashboard(request):
    return render(request, 'annotator/dashboard.html')


@login_required
def dataset_list(request):
    datasets = Dataset.objects.filter(
        user=request.user
    ).prefetch_related('images')

    return render(request, 'annotator/dataset_list.html', {
        'datasets': datasets
    })


@login_required
def create_dataset(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()

        if name:
            Dataset.objects.create(
                name=name,
                user=request.user
            )
            messages.success(request, 'Dataset created successfully!')
            return redirect('dataset_list')

    return render(request, 'annotator/create_dataset.html')


@login_required
def delete_dataset(request, dataset_id):
    if request.method == 'POST':
        dataset = Dataset.objects.filter(
            id=dataset_id,
            user=request.user
        ).first()

        if dataset:
            dataset.delete()
            messages.success(request, 'Dataset deleted successfully!')

    return redirect('dataset_list')



@login_required
def upload_images(request, dataset_id):
    dataset = Dataset.objects.filter(
        id=dataset_id,
        user=request.user
    ).first()

    if not dataset:
        return redirect('dataset_list')

    if request.method == 'POST':
        uploaded_images = request.FILES.getlist('images')
        total_uploaded = 0

        if not uploaded_images:
            messages.warning(request, 'Please select images.')

        else:
            for uploaded_image in uploaded_images:
                if uploaded_image.size > MAX_IMAGE_SIZE:
                    continue

                extension = PurePosixPath(
                    uploaded_image.name
                ).suffix.lower()

                if extension not in ALLOWED_EXTENSIONS:
                    continue

                try:
                    with PILImage.open(uploaded_image) as img:
                        img.verify()

                    uploaded_image.seek(0)

                    Image.objects.create(
                        dataset=dataset,
                        image=uploaded_image
                    )

                    total_uploaded += 1

                except Exception:
                    continue

            if total_uploaded:
                messages.success(
                    request,
                    f'{total_uploaded} images uploaded successfully!'
                )
            else:
                messages.warning(
                    request,
                    'No valid images were uploaded.'
                )

        return redirect('image_gallery', dataset.id)

    return render(request, 'annotator/upload_images.html', {
        'dataset': dataset
    })


@login_required
def image_gallery(request, dataset_id):
    dataset = Dataset.objects.filter(
        id=dataset_id,
        user=request.user
    ).first()

    if not dataset:
        return redirect('dataset_list')

    images_list = dataset.images.all().order_by('-id')

    paginator = Paginator(images_list, 100)
    page_number = request.GET.get('page')
    images = paginator.get_page(page_number)

    return render(request, 'annotator/image_gallery.html', {
        'dataset': dataset,
        'images': images
    })

@login_required
def add_annotation(request, image_id):
    image = Image.objects.filter(
        id=image_id,
        dataset__user=request.user
    ).first()

    if not image:
        return redirect('dataset_list')

    if request.method == 'POST':
        label = request.POST.get('label', '').strip()

        if label:
            Annotation.objects.create(
                image=image,
                label=label,
                created_by=request.user
            )

            messages.success(request, 'Annotation added successfully!')
            return redirect('image_gallery', image.dataset.id)

    return render(request, 'annotator/add_annotation.html', {
        'image': image
    })

@login_required
def edit_annotation(request, annotation_id):
    annotation = Annotation.objects.filter(
        id=annotation_id,
        image__dataset__user=request.user
    ).first()

    if not annotation:
        return redirect('dataset_list')

    if request.method == 'POST':
        label = request.POST.get('label', '').strip()

        if label:
            annotation.label = label
            annotation.save()

            messages.success(request, 'Annotation updated successfully!')

            return redirect(
                'image_gallery',
                annotation.image.dataset.id
            )

    return render(request, 'annotator/edit_annotation.html', {
        'annotation': annotation
    })


@login_required
def delete_annotation(request, annotation_id):
    annotation = Annotation.objects.filter(
        id=annotation_id,
        image__dataset__user=request.user
    ).first()

    if annotation and request.method == 'POST':
        dataset_id = annotation.image.dataset.id
        annotation.delete()

        messages.success(request, 'Annotation deleted successfully!')
        return redirect('image_gallery', dataset_id)

    return redirect('dataset_list')


@login_required
def export_csv(request, dataset_id):
    dataset = Dataset.objects.filter(
        id=dataset_id,
        user=request.user
    ).first()

    if not dataset:
        return redirect('dataset_list')

    response = HttpResponse(content_type='text/csv')

    response['Content-Disposition'] = (
        f'attachment; filename="dataset_{dataset.id}.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        'Dataset',
        'Image ID',
        'Image Path',
        'Annotation ID',
        'Label'
    ])

    images = dataset.images.prefetch_related('annotations')

    for image in images:
        annotations = image.annotations.all()

        if annotations.exists():
            for annotation in annotations:
                writer.writerow([
                    dataset.name,
                    image.id,
                    image.image.name,
                    annotation.id,
                    annotation.label
                ])
        else:
            writer.writerow([
                dataset.name,
                image.id,
                image.image.name,
                '',
                ''
            ])

    return response


@login_required
def export_json(request, dataset_id):
    dataset = Dataset.objects.filter(
        id=dataset_id,
        user=request.user
    ).first()

    if not dataset:
        return redirect('dataset_list')

    data = {
        'dataset_name': dataset.name,
        'dataset_id': dataset.id,
        'images': []
    }

    images = dataset.images.prefetch_related('annotations')

    for image in images:

        image_data = {
            'image_id': image.id,
            'image_path': image.image.name,
            'annotations': []
        }

        for annotation in image.annotations.all():
            image_data['annotations'].append({
                'annotation_id': annotation.id,
                'label': annotation.label
            })

        data['images'].append(image_data)

    response = HttpResponse(
        json.dumps(data, indent=4),
        content_type='application/json'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="dataset_{dataset.id}.json"'
    )

    return response

@login_required
def annotations_dashboard(request):
    annotations = Annotation.objects.filter(
        image__dataset__user=request.user
    ).select_related(
        'image',
        'image__dataset'
    ).order_by('-id')

    return render(
        request,
        'annotator/annotations_dashboard.html',
        {
            'annotations': annotations
        }
    )

@login_required
def bulk_annotate(request, dataset_id):

    dataset = Dataset.objects.filter(
        user=request.user,
        id=dataset_id
    ).first()

    if not dataset:
        return redirect('dataset_list')

    images_list = dataset.images.all().order_by('id')

    paginator = Paginator(images_list, 100)

    if request.method == 'POST':
        page_number = request.POST.get('page', '1')
    else:
        page_number = request.GET.get('page', '1')

    page_obj = paginator.get_page(page_number)

    bulk_url = (
        f"{reverse('bulk_annotate', args=[dataset_id])}"
        f"?page={page_obj.number}"
    )

    if request.method == 'POST':

        selected_ids = request.POST.getlist('image_ids')
        mode = request.POST.get('mode')

        if not selected_ids:
            messages.warning(request, 'Please select at least one image.')
            return redirect(bulk_url)

        try:
            selected_ids = {int(image_id) for image_id in selected_ids}
        except (TypeError, ValueError):
            messages.error(request, 'Invalid image selection.')
            return redirect(bulk_url)

        page_image_ids = set(
            page_obj.object_list.values_list('id', flat=True)
        )

        if not selected_ids.issubset(page_image_ids):
            messages.error(request, 'Invalid image selection.')
            return redirect(bulk_url)

        if mode not in ['same', 'different']:
            messages.error(request, 'Invalid annotation mode.')
            return redirect(bulk_url)

        
        selected_images = list(
    Image.objects.filter(
        dataset=dataset,
        id__in=selected_ids
    )
)

        annotations_to_create = []

        for image in selected_images:

            if mode == 'same':
                label = request.POST.get('common_label', '').strip()
            else:
                label = request.POST.get(
                    f'label_{image.id}', ''
                ).strip()

            if not label:
                messages.error(
                    request,
                    f'Please provide a label for image {image.id}.'
                )
                return redirect(bulk_url)

            annotations_to_create.append(
                Annotation(
                    image=image,
                    label=label,
                    created_by=request.user,
                    is_current=True
                )
            )

        with transaction.atomic():

            selected_image_ids = [
                image.id for image in selected_images
            ]

            Annotation.objects.filter(
                image_id__in=selected_image_ids,
                is_current=True
            ).update(is_current=False)

            Annotation.objects.bulk_create(
                annotations_to_create
            )

        messages.success(
            request,
            f'{len(annotations_to_create)} images annotated successfully!'
        )

        return redirect(bulk_url)

    return render(
        request,
        'annotator/bulk_annotate.html',
        {
            'dataset': dataset,
            'images': page_obj,
            'page_obj': page_obj
        }
    )

@login_required
def delete_image(request, image_id):

    if request.method != 'POST':
        return redirect('dataset_list')

    image = Image.objects.filter(
        id=image_id,
        dataset__user=request.user
    ).first()

    if not image:
        messages.error(request, 'Image not found.')
        return redirect('dataset_list')

    dataset_id = image.dataset_id
    image_name = image.image.name
    image_storage = image.image.storage

    image.delete()

    if image_name:
        image_storage.delete(image_name)

    messages.success(request, 'Image deleted successfully!')

    return redirect('image_gallery', dataset_id=dataset_id)


@login_required
def bulk_delete_images(request, dataset_id):

    if request.method != 'POST':
        return redirect('image_gallery', dataset_id=dataset_id)

    dataset = Dataset.objects.filter(
        id=dataset_id,
        user=request.user
    ).first()

    if not dataset:
        return redirect('dataset_list')

    selected_ids = request.POST.getlist('image_ids')

    if not selected_ids:
        messages.warning(request, 'Please select images.')
        return redirect('image_gallery', dataset_id=dataset_id)

    selected_images = list(
        dataset.images.filter(id__in=selected_ids)
    )

    if not selected_images:
        messages.warning(request, 'No valid images selected.')
        return redirect('image_gallery', dataset_id=dataset_id)

    files_to_delete = [
        (image.image.storage, image.image.name)
        for image in selected_images if image.image
    ]

    with transaction.atomic():
        for image in selected_images:
            image.delete()

    for storage, file_name in files_to_delete:
        if file_name:
            storage.delete(file_name)

    messages.success(
        request,
        f'{len(selected_images)} images deleted successfully!'
    )

    return redirect('image_gallery', dataset_id=dataset_id)

@login_required
def ai_auto_annotate(request, dataset_id):

    if request.method != 'POST':
        return redirect('dataset_list')

    dataset = Dataset.objects.filter(
        id=dataset_id,
        user=request.user
    ).first()

    if not dataset:
        return redirect('dataset_list')

    images = dataset.images.filter(
        ai_scan_status='pending'
    ).order_by('id')[:20]

    if not images:
        messages.success(
            request,
            'No pending images left to scan!'
        )
        return redirect('image_gallery', dataset_id=dataset.id)

    processed = 0
    failed = 0

    for image in images:
        try:
            results = detect_objects(image.image.path)

            with PILImage.open(image.image.path) as img:
                image_width, image_height = img.size

            annotations = []

            for item in results:
                annotations.append(
                    Annotation(
                        image=image,
                        label=item['label'],
                        created_by=request.user,
                        x=item['x'] / image_width,
                        y=item['y'] / image_height,
                        width=item['width'] / image_width,
                        height=item['height'] / image_height,
                        is_ai_generated=True,
                        is_approved=False,
                        is_current=False
                    )
                )

            with transaction.atomic():
                Annotation.objects.bulk_create(annotations)

                image.ai_scan_status = 'scanned'
                image.ai_scanned_at = timezone.now()
                image.save(
                    update_fields=[
                        'ai_scan_status',
                        'ai_scanned_at'
                    ]
                )

            processed += 1

        except Exception:
            image.ai_scan_status = 'failed'
            image.save(update_fields=['ai_scan_status'])
            failed += 1

    messages.info(
        request,
        f'Batch complete: {processed} images scanned, '
        f'{failed} failed. Click AI Auto Annotate again '
        f'to process the next batch.'
    )

    return redirect('image_gallery', dataset_id=dataset.id)


@login_required
def ai_suggestions(request, dataset_id):

    dataset = Dataset.objects.filter(
        id=dataset_id,
        user=request.user
    ).first()

    if not dataset:
        return redirect('dataset_list')

    if request.method == 'POST':
        annotation_id = request.POST.get('annotation_id')
        action = request.POST.get('action')

        annotation = Annotation.objects.filter(
            id=annotation_id,
            image__dataset=dataset,
            is_ai_generated=True,
            is_approved=False
        ).first()

        if annotation:
            if action == 'approve':
                annotation.is_approved = True
                annotation.is_current = True
                annotation.save()
                messages.success(request, 'AI suggestion approved!')

            elif action == 'reject':
                annotation.delete()
                messages.info(request, 'AI suggestion rejected.')

        return redirect('ai_suggestions', dataset_id=dataset.id)

    suggestions = Annotation.objects.filter(
        image__dataset=dataset,
        is_ai_generated=True,
        is_approved=False
    ).select_related('image').order_by('id')

    return render(
        request,
        'annotator/ai_suggestions.html',
        {
            'dataset': dataset,
            'suggestions': suggestions
        }
    )
