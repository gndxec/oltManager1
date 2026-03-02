from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('olts', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='TrapModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('source_ip', models.GenericIPAddressField(verbose_name='IP Origen')),
                ('oid', models.CharField(max_length=500, verbose_name='OID')),
                ('trap_type', models.CharField(max_length=200, verbose_name='Tipo de Trap')),
                ('severity', models.CharField(
                    max_length=20,
                    choices=[
                        ('critical','Critical'),('major','Major'),('minor','Minor'),
                        ('warning','Warning'),('informational','Informational'),('cleared','Cleared'),
                    ],
                    verbose_name='Severidad',
                )),
                ('varbinds', models.JSONField(default=dict, verbose_name='Varbinds')),
                ('raw_data', models.TextField(verbose_name='Datos crudos')),
                ('received_at', models.DateTimeField(auto_now_add=True, verbose_name='Recibido en')),
                ('processed', models.BooleanField(default=False, verbose_name='Procesado')),
                ('processing_error', models.TextField(blank=True, null=True, verbose_name='Error de procesamiento')),
                ('olt', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='traps',
                    to='olts.oltmodel',
                    verbose_name='OLT',
                )),
            ],
            options={
                'verbose_name': 'Trap SNMP',
                'verbose_name_plural': 'Traps SNMP',
                'db_table': 'traps',
                'ordering': ['-received_at'],
            },
        ),
        migrations.AddIndex(
            model_name='trapmodel',
            index=models.Index(fields=['olt', 'received_at'], name='traps_olt_received_idx'),
        ),
        migrations.AddIndex(
            model_name='trapmodel',
            index=models.Index(fields=['processed'], name='traps_processed_idx'),
        ),
        migrations.AddIndex(
            model_name='trapmodel',
            index=models.Index(fields=['source_ip'], name='traps_source_ip_idx'),
        ),
    ]
