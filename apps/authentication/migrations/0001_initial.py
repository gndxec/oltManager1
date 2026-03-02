from django.db import migrations


class Migration(migrations.Migration):
    """
    La app authentication usa el modelo User de Django (django.contrib.auth).
    No tiene modelos propios, por lo que esta migración está vacía.
    """
    initial = True
    dependencies = [
        ('auth', '0001_initial'),
    ]
    operations = []
