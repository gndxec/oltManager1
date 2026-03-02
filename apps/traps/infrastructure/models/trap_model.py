from django.db import models
from apps.olts.infrastructure.models.olt_model import OltModel


class TrapModel(models.Model):
    SEVERITY_CHOICES = [
        ('critical', 'Critical'),
        ('major', 'Major'),
        ('minor', 'Minor'),
        ('warning', 'Warning'),
        ('informational', 'Informational'),
        ('cleared', 'Cleared'),
    ]

    olt = models.ForeignKey(
        OltModel, on_delete=models.CASCADE, related_name='traps', verbose_name="OLT"
    )
    source_ip = models.GenericIPAddressField(verbose_name="IP Origen")
    oid = models.CharField(max_length=500, verbose_name="OID")
    trap_type = models.CharField(max_length=200, verbose_name="Tipo de Trap")
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, verbose_name="Severidad")
    varbinds = models.JSONField(default=dict, verbose_name="Varbinds")
    raw_data = models.TextField(verbose_name="Datos crudos")
    received_at = models.DateTimeField(auto_now_add=True, verbose_name="Recibido en")
    processed = models.BooleanField(default=False, verbose_name="Procesado")
    processing_error = models.TextField(null=True, blank=True, verbose_name="Error de procesamiento")

    class Meta:
        db_table = 'traps'
        verbose_name = 'Trap SNMP'
        verbose_name_plural = 'Traps SNMP'
        ordering = ['-received_at']
        indexes = [
            models.Index(fields=['olt', 'received_at']),
            models.Index(fields=['processed']),
            models.Index(fields=['source_ip']),
        ]

    def __str__(self):
        return f"{self.trap_type} ({self.source_ip}) - {self.received_at}"
