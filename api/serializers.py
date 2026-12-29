from rest_framework import serializers

from accounts.models import User
from articles.models import Article
from newsletters.models import Newsletter
from publishers.models import Publisher


class UserSerializer(serializers.ModelSerializer):
    """Expose safe user profile fields without credentials."""

    class Meta:
        model = User
        fields = ("id", "username", "email", "role")
        read_only_fields = fields


class PublisherSerializer(serializers.ModelSerializer):
    """Serialise publication details and associated staff usernames."""

    editors = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field="username"
    )
    journalists = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field="username"
    )

    class Meta:
        model = Publisher
        fields = (
            "id",
            "name",
            "description",
            "editors",
            "journalists",
            "created_at",
        )


class ArticleSerializer(serializers.ModelSerializer):
    """Serialise article data while deriving authorship from the token user."""

    author = serializers.SlugRelatedField(
        read_only=True, slug_field="username"
    )
    publisher_name = serializers.CharField(
        source="publisher.name", read_only=True
    )

    class Meta:
        model = Article
        fields = (
            "id",
            "title",
            "content",
            "author",
            "publisher",
            "publisher_name",
            "created_at",
            "updated_at",
            "approved",
            "approved_by",
        )
        read_only_fields = (
            "id",
            "author",
            "created_at",
            "updated_at",
            "approved",
            "approved_by",
        )

    def validate_publisher(self, publisher):
        """Ensure journalists submit to publishers they are associated with."""
        user = self.context["request"].user
        if (
            publisher
            and user.role == User.Role.JOURNALIST
            and not publisher.journalists.filter(pk=user.pk).exists()
        ):
            raise serializers.ValidationError(
                "You must be associated with this publisher."
            )
        return publisher


class NewsletterSerializer(serializers.ModelSerializer):
    """Serialise newsletters with article identifiers."""

    author = serializers.SlugRelatedField(
        read_only=True, slug_field="username"
    )
    articles = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Article.objects.all(), required=False
    )

    class Meta:
        model = Newsletter
        fields = (
            "id",
            "title",
            "description",
            "created_at",
            "author",
            "articles",
        )
        read_only_fields = ("id", "created_at", "author")

    def validate_articles(self, articles):
        """Prevent newsletters from including unapproved articles."""
        user = self.context["request"].user
        if user.role == User.Role.READER and any(
            not article.approved for article in articles
        ):
            raise serializers.ValidationError(
                "Newsletters may only include approved articles."
            )
        return articles
