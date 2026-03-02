from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='OltModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=100, unique=True, verbose_name='Nombre')),
                ('ip_address', models.GenericIPAddressField(unique=True, verbose_name='Dirección IP')),
                ('password', models.CharField(max_length=255, verbose_name='Contraseña')),
                ('snmp_port', models.PositiveIntegerField(default=161, verbose_name='Puerto SNMP')),
                ('ssh_port', models.PositiveIntegerField(default=22, verbose_name='Puerto SSH')),
                ('is_active', models.BooleanField(default=True, verbose_name='Estado')),
                ('registered_at', models.DateTimeField(auto_now_add=True, verbose_name='Fecha de registro')),
                ('created_by', models.ForeignKey(
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='olts',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='Creado por',
                )),
            ],
            options={
                'verbose_name': 'OLT',
                'verbose_name_plural': 'OLTs',
                'db_table': 'olts',
                'ordering': ['-registered_at'],
            },
        ),
    ]
