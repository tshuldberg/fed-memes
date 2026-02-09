from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVector
from django.db import migrations


def create_postgres_search_index(_apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    schema_editor.execute(
        """
        CREATE INDEX IF NOT EXISTS meme_search_idx
        ON memes_meme
        USING GIN (to_tsvector('simple', coalesce(title, '') || ' ' || coalesce(description, '')));
        """
    )


def drop_postgres_search_index(_apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    schema_editor.execute("DROP INDEX IF EXISTS meme_search_idx;")


class Migration(migrations.Migration):
    dependencies = [
        ("memes", "0001_initial"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(create_postgres_search_index, drop_postgres_search_index),
            ],
            state_operations=[
                migrations.AddIndex(
                    model_name="meme",
                    index=GinIndex(
                        SearchVector("title", "description"),
                        name="meme_search_idx",
                    ),
                ),
            ],
        ),
    ]

