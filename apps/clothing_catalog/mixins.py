from common.images import ImageUploadError, upload_image

from .models import ClothingImage


class ClothingImageUploadMixin:
    def form_valid(self, form):
        images = list(form.cleaned_data.get("new_images", []))
        if images:
            try:
                folder = f"swapify/clothing/{self.request.user.pk}"
                form.instance.image = upload_image(images.pop(0), folder=folder)
                for image in images:
                    form.instance._pending_images = [
                        *getattr(form.instance, "_pending_images", []),
                        upload_image(image, folder=folder),
                    ]
            except ImageUploadError as error:
                form.add_error("new_images", str(error))
                return self.form_invalid(form)
        response = super().form_valid(form)
        for image in getattr(self.object, "_pending_images", []):
            ClothingImage.objects.create(clothing=self.object, image=image)
        return response
