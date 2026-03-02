from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('olts', '0001_initial'),
        ('traps', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='AlarmModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('title', models.CharField(max_length=300, verbose_name='Título')),
                ('description', models.TextField(verbose_name='Descripción')),
                ('severity', models.CharField(
                    max_length=20,
                    choices=[
                        ('critical','Crítica'),('major','Mayor'),('minor','Menor'),
                        ('warning','Advertencia'),('informational','Informativa'),
                    ],
                    verbose_name='Severidad',
                )),
                ('status', models.CharField(
                    max_length=20,
                    choices=[('active','Activa'),('acknowledged','Reconocida'),('resolved','Resuelta')],
                    default='active',
                    verbose_name='Estado',
                )),
                ('source_ip', models.GenericIPAddressField(verbose_name='IP Origen')),
                ('trap_oid', models.CharField(max_length=500, verbose_name='OID del Trap')),
                ('raised_at', models.DateTimeField(auto_now_add=True, verbose_name='Levantada en')),
                ('acknowledged_at', models.DateTimeField(blank=True, null=True, verbose_name='Reconocida en')),
                ('resolved_at', models.DateTimeField(blank=True, null=True, verbose_name='Resuelta en')),
                ('notes', models.TextField(blank=True, null=True, verbose_name='Notas')),
                ('olt', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='alarms',
                    to='olts.oltmodel',
                    verbose_name='OLT',
                )),
                ('trap', models.ForeignKey(
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='alarms',
                    to='traps.trapmodel',
                    verbose_name='Trap origen',
                )),
                ('acknowledged_by', models.ForeignKey(
                    blank=True, null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='acknowledged_alarms',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='Reconocida por',
                )),
                ('resolved_by', models.ForeignKey(
                    blank=True, null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='resolved_alarms',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='Resuelta por',
                )),
            ],
            options={
                'verbose_name': 'Alarma',
                'verbose_name_plural': 'Alarmas',
                'db_table': 'alarms',
                'ordering': ['-raised_at'],
            },
        ),
        migrations.AddIndex(
            model_name='alarmmodel',
            index=models.Index(fields=['status', 'severity'], name='alarms_status_sev_idx'),
        ),
        migrations.AddIndex(
            model_name='alarmmodel',
            index=models.Index(fields=['olt', 'status'], name='alarms_olt_status_idx'),
        ),
        migrations.AddIndex(
            model_name='alarmmodel',
            index=models.Index(fields=['trap_oid', 'status'], name='alarms_oid_status_idx'),
        ),
    ]
