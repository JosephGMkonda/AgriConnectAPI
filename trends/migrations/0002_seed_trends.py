from django.db import migrations


TRENDS = [
    {
        'title': 'What is the best fertilizer for maize in Malawi?',
        'meta': 'Question • 24 answers',
        'icon': 'help-circle-outline',
        'category': 'Questions',
    },
    {
        'title': 'Farmers share tips for reducing post-harvest losses',
        'meta': 'Article • 5 min read',
        'icon': 'document-text-outline',
        'category': 'Articles',
    },
    {
        'title': 'How to improve irrigation during dry season',
        'meta': 'Discussion • 18 comments',
        'icon': 'chatbubbles-outline',
        'category': 'Discussions',
    },
]


def seed_trends(apps, schema_editor):
    Trend = apps.get_model('trends', 'Trend')
    for item in TRENDS:
        Trend.objects.get_or_create(title=item['title'], defaults=item)


def unseed_trends(apps, schema_editor):
    Trend = apps.get_model('trends', 'Trend')
    Trend.objects.filter(title__in=[item['title'] for item in TRENDS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('trends', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_trends, unseed_trends),
    ]
