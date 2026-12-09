from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from common.images import ImageUploadError, upload_image, validate_uploaded_image

from .models import Clothing, ClothingImage


class ClothingSerializer(serializers.ModelSerializer):
    owner = serializers.CharField(source="owner.username", read_only=True)
    image_url = serializers.CharField(read_only=True)
    image_urls = serializers.ListField(child=serializers.CharField(), read_only=True)

    class Meta:
        model = Clothing
        fields = [
            "id",
            "uuid",
            "owner",
            "name",
            "description",
            "image_url",
            "image_urls",
            "type",
            "size",
            "condition",
            "status",
            "exchange_methods",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class ClothingWriteSerializer(serializers.ModelSerializer):
    new_image = serializers.ImageField(required=False, write_only=True)
    new_images = serializers.ListField(
        child=serializers.ImageField(), required=False, write_only=True, max_length=3
    )
    exchange_methods = serializers.ListField(
        child=serializers.ChoiceField(
            choices=(("meetup", "Meetup"), ("delivery", "Delivery"))
        ),
        required=False,
    )

    class Meta:
        model = Clothing
        fields = [
            "name",
            "description",
            "new_image",
            "new_images",
            "type",
            "size",
            "condition",
            "exchange_methods",
        ]

    def validate_new_image(self, value):
        try:
            validate_uploaded_image(value)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages) from error
        return value

    def validate_new_images(self, images):
        for image in images:
            try:
                validate_uploaded_image(image)
            except DjangoValidationError as error:
                raise serializers.ValidationError(error.messages) from error
        return images

    def validate(self, attrs):
        images = attrs.get("new_images", [])
        legacy_image = attrs.get("new_image")
        if legacy_image:
            images = [legacy_image, *images]
        current_count = len(self.instance.image_urls) if self.instance else 0
        if current_count + len(images) > 3:
            raise serializers.ValidationError(
                {"new_images": "Choose up to 3 photos per item."}
            )
        if self.instance is None and not images:
            raise serializers.ValidationError({"new_image": "This field is required."})
        attrs["_images_to_upload"] = images
        return attrs

    def _upload_image(self, image):
        try:
            return upload_image(
                image,
                folder=f"swapify/clothing/{self.context['request'].user.pk}",
            )
        except ImageUploadError as error:
            raise serializers.ValidationError({"new_image": str(error)}) from error

    def _take_images(self, validated_data):
        validated_data.pop("new_image", None)
        validated_data.pop("new_images", None)
        return validated_data.pop("_images_to_upload", [])

    def create(self, validated_data):
        images = self._take_images(validated_data)
        if images:
            validated_data["image"] = self._upload_image(images.pop(0))
        clothing = super().create(validated_data)
        self._save_additional_images(clothing, images)
        return clothing

    def update(self, instance, validated_data):
        images = self._take_images(validated_data)
        clothing = super().update(instance, validated_data)
        self._save_additional_images(clothing, images)
        return clothing

    def _save_additional_images(self, clothing, images):
        for image in images:
            ClothingImage.objects.create(
                clothing=clothing, image=self._upload_image(image)
            )
