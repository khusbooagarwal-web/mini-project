import argparse

from media import MediaFactory
from notifications import get_notifications
from repository import (
    add_favorite,
    add_media,
    create_user,
    get_recommendations,
    get_top_rated,
    list_media,
    search_media,
)
from review_service import (
    ReviewInput,
    add_bulk_reviews,
    add_review,
    get_cached_media_reviews,
    read_bulk_review_file,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Media Review CLI")
    operations = parser.add_mutually_exclusive_group(required=True)

    parser.add_argument(
        "--user-id",
        type=int,
        help="User ID for review operations",
    )

    operations.add_argument(
        "--list",
        action="store_true",
        help="List all media",
    )
    operations.add_argument(
        "--add-user",
        metavar="USERNAME",
        help="Create a user",
    )
    operations.add_argument(
        "--add-media",
        nargs=2,
        metavar=("TYPE", "TITLE"),
        help="Add media (TYPE: movie, web_show, or song)",
    )
    operations.add_argument(
        "--review",
        nargs=3,
        metavar=("MEDIA_ID", "RATING", "COMMENT"),
        help="Submit a review",
    )
    operations.add_argument(
        "--reviews",
        metavar="MEDIA_ID",
        help="Show reviews for a media item",
    )
    operations.add_argument(
        "--bulk-review",
        nargs=2,
        metavar=("FILE_NAME", "USER_ID"),
        help="Submit multiple reviews from a file",
    )
    operations.add_argument(
        "--search",
        metavar="TITLE",
        help="Search media by title",
    )
    operations.add_argument(
        "--top-rated",
        action="store_true",
        help="Show top-rated media",
    )
    operations.add_argument(
        "--recommend",
        metavar="USER_ID",
        help="Recommend media for a user",
    )
    operations.add_argument(
        "--notification",
        type=int,
        metavar="MEDIA_ID",
        help="Show unread notifications for a media item",
    )
    operations.add_argument(
        "--favorite",
        nargs=2,
        metavar=("USER_ID", "MEDIA_ID"),
        help="Favorite a media item",
    )

    args = parser.parse_args()

    if args.add_user is not None:
        try:
            user_id = create_user(args.add_user)
        except ValueError as error:
            parser.error(str(error))
        print(f"Created user with ID: {user_id}")
        return

    if args.add_media is not None:
        media_type, title = args.add_media
        try:
            media = MediaFactory.create(media_type, title)
        except ValueError as error:
            parser.error(str(error))

        media_id = add_media(media)
        print(f"Added media with ID: {media_id}")
        return
    if args.review is not None:
        if args.user_id is None:
            parser.error("--review requires --user-id")

        media_id_text, rating_text, comment = args.review
        try:
            review = ReviewInput(
                media_id=int(media_id_text),
                user_id=args.user_id,
                rating=int(rating_text),
                comment=comment,
            )
            review_id = add_review(review)
        except (ValueError, RuntimeError) as error:
            parser.error(str(error))

        print(f"Submitted review with ID: {review_id}")
        return

    if args.bulk_review is not None:
        file_name, user_id_text = args.bulk_review
        try:
            reviews = read_bulk_review_file(file_name, int(user_id_text))
            review_ids = add_bulk_reviews(reviews)
        except (ValueError, RuntimeError) as error:
            parser.error(str(error))

        print("Submitted review IDs:", *review_ids)
        return

    if args.search is not None:
        print("ID\tTYPE\tTITLE")
        for media_id, title, media_type in search_media(args.search):
            print(f"{media_id}\t{media_type}\t{title}")
        return

    if args.top_rated:
        print("ID\tTYPE\tTITLE\tAVERAGE")
        for media_id, title, media_type, rating in get_top_rated():
            print(f"{media_id}\t{media_type}\t{title}\t{rating}")
        return

    if args.recommend is not None:
        print("ID\tTYPE\tTITLE\tAVERAGE")
        for media_id, title, media_type, rating in get_recommendations(
            int(args.recommend)
        ):
            print(f"{media_id}\t{media_type}\t{title}\t{rating}")
        return

    if args.notification is not None:
        if args.user_id is None:
            parser.error("--notification requires --user-id")

        notifications = get_notifications(args.user_id, args.notification)
        if not notifications:
            print("No unread notifications.")
            return

        print("REVIEW_ID\tRATING\tCOMMENT\tCREATED_AT")
        for notification in notifications:
            print(
                f"{notification['review_id']}\t{notification['rating']}\t"
                f"{notification['comment']}\t{notification['created_at']}"
            )
        return

    if args.favorite is not None:
        user_id_text, media_id_text = args.favorite
        try:
            add_favorite(int(user_id_text), int(media_id_text))
        except (ValueError, RuntimeError) as error:
            parser.error(str(error))

        print("Media added to favorites")
        return

    if args.reviews is not None:
        try:
            reviews = get_cached_media_reviews(int(args.reviews))
        except ValueError as error:
            parser.error(str(error))

        print("REVIEW_ID\tUSER_ID\tRATING\tCOMMENT\tCREATED_AT")
        for review in reviews:
            print(
                f"{review['id']}\t{review['user_id']}\t{review['rating']}\t"
                f"{review['comment']}\t{review['created_at']}"
            )
        return

    print("ID\tTYPE\tTITLE")
    for media_id, title, media_type in list_media():
        print(f"{media_id}\t{media_type}\t{title}")


if __name__ == "__main__":
    main()